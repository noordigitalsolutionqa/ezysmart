from django.db.models import Avg, Count

from orders.models import OrderItem

from .models import Review


def has_verified_purchase(user, product):

    if not user.is_authenticated:
        return False

    return OrderItem.objects.filter(
        order__user=user,
        order__status='delivered',
        product=product
    ).exists()


def rating_summary(product):

    reviews = Review.objects.filter(
        product=product,
        status='approved'
    )

    result = reviews.aggregate(
        average=Avg('rating'),
        count=Count('id')
    )

    counts = {
        row['rating']: row['count']
        for row in reviews.values('rating').annotate(
            count=Count('id')
        )
    }

    total = result['count']

    distribution = []

    for stars in range(5, 0, -1):

        count = counts.get(stars, 0)

        distribution.append({
            'stars': stars,
            'count': count,
            'percentage': round(
                count * 100 / total
            ) if total else 0
        })

    return {
        'average': round(result['average'] or 0, 1),
        'count': total,
        'distribution': distribution
    }
