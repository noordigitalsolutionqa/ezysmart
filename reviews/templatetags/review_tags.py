from django import template
from django.db.models import Count

from reviews.models import Review, ProductQuestion
from reviews.services import (
    rating_summary,
    has_verified_purchase
)

register = template.Library()


@register.inclusion_tag(
    'reviews/product_reviews.html',
    takes_context=True
)
def product_reviews(context, product):

    request = context['request']

    reviews = Review.objects.filter(
        product=product,
        status='approved'
    ).annotate(
        helpful_count=Count('helpful_votes')
    ).prefetch_related('images')[:20]

    questions = ProductQuestion.objects.filter(
        product=product,
        is_approved=True
    ).exclude(answer='')[:20]

    return {
        'request': request,
        'product': product,
        'reviews': reviews,
        'questions': questions,
        'summary': rating_summary(product),
        'can_review': has_verified_purchase(
            request.user,
            product
        )
    }
