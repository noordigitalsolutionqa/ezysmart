from difflib import SequenceMatcher
from decimal import Decimal, InvalidOperation
from datetime import timedelta

from django.db.models import (
    Q,
    Avg,
    Count,
    Exists,
    OuterRef,
    Case,
    When,
    IntegerField
)

from django.utils import timezone

from products.models import Product, ProductVariant

from .models import SearchLog


def normalize_query(value):

    return ' '.join(
        str(value or '').strip().split()
    )[:150]


def active_products():

    return Product.objects.filter(
        is_active=True,
        category__is_active=True
    ).select_related(
        'category',
        'brand'
    )


def search_products(query):

    query = normalize_query(query)

    products = active_products()

    if not query:
        return products.order_by('-created_at')

    condition = Q()

    for word in query.split()[:8]:

        condition &= (
            Q(name__icontains=word)
            | Q(sku__icontains=word)
            | Q(description__icontains=word)
            | Q(short_description__icontains=word)
            | Q(category__name__icontains=word)
            | Q(brand__name__icontains=word)
            | Q(
                variants__sku__icontains=word,
                variants__is_active=True
            )
        )

    results = products.filter(
        condition
    ).annotate(
        relevance=Case(
            When(sku__iexact=query, then=100),
            When(name__iexact=query, then=90),
            When(name__istartswith=query, then=80),
            When(name__icontains=query, then=60),
            default=10,
            output_field=IntegerField()
        )
    ).distinct().order_by(
        '-relevance',
        '-is_featured',
        '-created_at'
    )

    if results.exists():
        return results

    # Basic typo tolerance for small catalogues.

    matches = []

    candidates = products.order_by(
        '-is_featured',
        '-created_at'
    ).values_list(
        'pk', 'name'
    )[:1500]

    for pk, name in candidates:

        name = name.lower()

        score = max(
            [SequenceMatcher(
                None,
                query.lower(),
                name
            ).ratio()]
            + [
                SequenceMatcher(
                    None,
                    query.lower(),
                    word
                ).ratio()
                for word in name.split()
            ]
        )

        if score >= 0.72:
            matches.append((pk, score))

    matches.sort(
        key=lambda item: item[1],
        reverse=True
    )

    ids = [pk for pk, score in matches[:50]]

    if not ids:
        return products.none()

    ordering = Case(
        *[
            When(pk=pk, then=position)
            for position, pk in enumerate(ids)
        ],
        output_field=IntegerField()
    )

    return products.filter(
        pk__in=ids
    ).order_by(ordering)


def parse_price(value):

    try:

        amount = Decimal(str(value))

        if (
            amount.is_finite()
            and 0 <= amount <= 100000000
        ):
            return amount

    except (InvalidOperation, ValueError):
        pass

    return None


def apply_filters(products, params):

    category = params.get('category', '')
    brand = params.get('brand', '')
    colour = params.get('colour', '')[:100]
    size = params.get('size', '')[:100]

    minimum = parse_price(params.get('min_price'))
    maximum = parse_price(params.get('max_price'))

    in_stock = params.get('stock') == '1'

    if category:
        products = products.filter(
            category__slug=category
        )

    if brand:
        products = products.filter(
            brand__slug=brand
        )

    variants = ProductVariant.objects.filter(
        product_id=OuterRef('pk'),
        is_active=True
    )

    if colour:
        variants = variants.filter(
            color__iexact=colour
        )

    if size:
        variants = variants.filter(
            size__iexact=size
        )

    if minimum is not None:
        variants = variants.filter(
            price__gte=minimum
        )

    if maximum is not None:
        variants = variants.filter(
            price__lte=maximum
        )

    if in_stock:
        variants = variants.filter(stock__gt=0)

    products = products.annotate(
        matching_variant=Exists(variants),
        has_variants=Exists(
            ProductVariant.objects.filter(
                product_id=OuterRef('pk')
            )
        )
    )

    simple = Q(has_variants=False)

    if minimum is not None:
        simple &= Q(price__gte=minimum)

    if maximum is not None:
        simple &= Q(price__lte=maximum)

    if in_stock:
        simple &= Q(stock__gt=0)

    if colour or size:
        products = products.filter(
            matching_variant=True
        )

    elif (
        minimum is not None
        or maximum is not None
        or in_stock
    ):
        products = products.filter(
            simple | Q(matching_variant=True)
        )

    products = products.annotate(
        average_rating=Avg(
            'reviews__rating',
            filter=Q(reviews__status='approved')
        )
    )

    rating = params.get('rating', '')

    if rating in ('1', '2', '3', '4', '5'):
        products = products.filter(
            average_rating__gte=int(rating)
        )

    sort = params.get('sort', '')

    if sort == 'price_low':
        products = products.order_by('price', 'pk')

    elif sort == 'price_high':
        products = products.order_by('-price', 'pk')

    elif sort == 'rating':
        products = products.order_by(
            '-average_rating',
            'pk'
        )

    elif sort == 'newest':
        products = products.order_by(
            '-created_at',
            'pk'
        )

    return products


def trending_searches():
    return []


def remember_product(request, product):

    history = request.session.get(
        'recently_viewed', []
    )

    history = [
        pk for pk in history
        if pk != product.pk
    ]

    history.insert(0, product.pk)

    request.session['recently_viewed'] = history[:20]


def recently_viewed(request, exclude=None):

    ids = request.session.get(
        'recently_viewed', []
    )

    ids = [
        pk for pk in ids
        if isinstance(pk, int) and pk != exclude
    ][:12]

    if not ids:
        return Product.objects.none()

    ordering = Case(
        *[
            When(pk=pk, then=position)
            for position, pk in enumerate(ids)
        ],
        output_field=IntegerField()
    )

    return active_products().filter(
        pk__in=ids
    ).order_by(ordering)


def similar_products(product):

    return active_products().filter(
        category=product.category
    ).exclude(
        pk=product.pk
    ).order_by(
        '-is_featured',
        '-is_new_arrival',
        '-created_at'
    )[:8]


def recommended_products(request):

    ids = request.session.get(
        'recently_viewed', []
    )[:10]

    categories = active_products().filter(
        pk__in=ids
    ).values_list(
        'category_id',
        flat=True
    )

    products = active_products().exclude(
        pk__in=ids
    )

    if ids:

        matches = products.filter(
            category_id__in=categories
        )

        if matches.exists():

            return matches.order_by(
                '-is_featured',
                '-created_at'
            )[:8]

    return products.order_by(
        '-is_featured',
        '-is_new_arrival',
        '-created_at'
    )[:8]
