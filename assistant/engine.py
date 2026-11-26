from django.urls import reverse

from orders.models import Order

from discovery.services import (
    search_products,
    apply_filters
)

from .models import KnowledgeEntry
from .nlp import (
    normalize,
    contains_phrase,
    detect_intent,
    extract_budget,
    extract_keywords
)


def response(message, products=None, links=None):

    return {
        'message': message,
        'products': products or [],
        'links': links or []
    }


def knowledge_answer(message):

    for entry in KnowledgeEntry.objects.filter(
        is_active=True
    )[:200]:

        keywords = [
            word.strip().lower()
            for word in entry.keywords.split(',')
            if word.strip()
        ]

        if any(
            contains_phrase(message, keyword)
            for keyword in keywords
        ):
            return entry.answer

    return None


def order_assistance(request):

    if not request.user.is_authenticated:

        return response(
            'Please sign in to view your orders.',
            links=[{
                'label': 'Sign In',
                'url': reverse('accounts:login')
            }]
        )

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')[:5]

    if not orders:

        return response(
            'You have not placed any orders yet.',
            links=[{
                'label': 'Start Shopping',
                'url': reverse('discovery:search')
            }]
        )

    lines = ['Here are your recent orders:']

    links = []

    for order in orders:

        lines.append(
            f'{order.order_number}: '
            f'{order.get_status_display()}'
        )

        links.append({
            'label': f'View {order.order_number}',
            'url': reverse(
                'orders:detail',
                args=[order.order_number]
            )
        })

    return response(
        '\n'.join(lines),
        links=links
    )


def shopping_assistance(message):

    budget = extract_budget(message)

    keywords = extract_keywords(message)

    params = {'stock': '1'}

    if budget is not None:

        params['max_price'] = str(budget)

    products = apply_filters(
        search_products(keywords),
        params
    )

    results = []

    for product in products[:6]:

        variants = product.variants.filter(
            is_active=True,
            stock__gt=0
        )

        if budget is not None:

            variants = variants.filter(
                price__lte=budget
            )

        if product.variants.exists():

            variant = variants.order_by('price').first()

            if not variant:
                continue

            price = variant.price

        else:

            price = product.price

        if budget is not None and price > budget:
            continue

        results.append({
            'name': product.name,
            'price': str(price),
            'image': (
                product.image.url
                if product.image else ''
            ),
            'url': reverse(
                'products:detail',
                args=[product.slug]
            )
        })

    if not results:

        return response(
            'I could not find matching products. '
            'Try another product name or budget.',
            links=[{
                'label': 'Explore All Products',
                'url': reverse('discovery:search')
            }]
        )

    text = 'Here are some available products you may like.'

    if budget is not None:

        text = (
            f'Here are some available products '
            f'within your ₹{budget:.2f} budget.'
        )

    return response(
        text,
        products=results
    )


def generate_reply(request, message, config):

    message = normalize(message)

    if not message:

        return response(
            'Please enter a question.'
        )

    intent = detect_intent(message)

    if intent == 'order':

        return order_assistance(request)

    if intent == 'cart':

        return response(
            'You can review your shopping bag here.',
            links=[{
                'label': 'View Shopping Bag',
                'url': reverse('cart:detail')
            }]
        )

    if intent == 'support':

        return response(config.support_message)

    answer = knowledge_answer(message)

    if answer:

        return response(answer)

    if intent == 'payment':

        return response(
            'Available payment methods are shown at checkout. '
            'Cash on delivery depends on your delivery location. '
            'Online payments depend on the current store settings.'
        )

    if intent == 'shipping':

        return response(
            'Delivery charges and estimated delivery times '
            'depend on your shipping address and order value. '
            'Please check your checkout summary.'
        )

    if intent == 'returns':

        return response(
            'You can review your order details to check '
            'available cancellation or return options. '
            'Eligibility depends on the order status '
            'and applicable store policies.'
        )

    if intent == 'greeting' and len(message.split()) <= 3:

        return response(config.welcome_message)

    return shopping_assistance(message)
