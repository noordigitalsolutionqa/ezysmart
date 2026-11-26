from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction, IntegrityError

from products.models import Product

from .models import (
    Review,
    HelpfulVote,
    ProductQuestion
)

from .forms import ReviewForm, QuestionForm
from .services import has_verified_purchase


@login_required
def submit_review(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    if not has_verified_purchase(request.user, product):

        messages.error(
            request,
            'Reviews are available after your order is delivered.'
        )

        return redirect('products:detail', slug=slug)

    existing = Review.objects.filter(
        product=product,
        user=request.user
    ).first()

    if request.method == 'POST':

        form = ReviewForm(
            request.POST,
            instance=existing
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    review = form.save(commit=False)

                    review.product = product
                    review.user = request.user
                    review.verified_purchase = True
                    review.status = 'pending'
                    review.admin_response = ''

                    review.save()

                messages.success(
                    request,
                    'Your review has been submitted for approval.'
                )

                return redirect(
                    'products:detail',
                    slug=slug
                )

            except IntegrityError:

                messages.error(
                    request,
                    'A review already exists. Please try again.'
                )

    else:

        form = ReviewForm(instance=existing)

    return render(
        request,
        'reviews/submit.html',
        {
            'product': product,
            'form': form
        }
    )


@login_required
@require_POST
def helpful_vote(request, pk):

    review = get_object_or_404(
        Review,
        pk=pk,
        status='approved',
        product__is_active=True,
        product__category__is_active=True
    )

    if review.user_id != request.user.pk:

        HelpfulVote.objects.get_or_create(
            review=review,
            user=request.user
        )

        messages.success(
            request,
            'Thank you for your feedback.'
        )

    return redirect(
        'products:detail',
        slug=review.product.slug
    )


@login_required
@require_POST
def ask_question(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    form = QuestionForm(request.POST)

    if form.is_valid():

        question = form.save(commit=False)

        question.product = product
        question.user = request.user
        question.is_approved = False

        question.save()

        messages.success(
            request,
            'Your question has been submitted.'
        )

    else:

        messages.error(
            request,
            'Please enter a valid question.'
        )

    return redirect(
        'products:detail',
        slug=slug
    )
