from django.test import TestCase
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.urls import reverse

from products.models import Product, Category

from .models import Review, HelpfulVote
from .services import (
    rating_summary,
    has_verified_purchase
)


class ReviewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='reviewcustomer'
        )

        category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='REV-001',
            description='Test product',
            price=699,
            stock=10
        )

        self.review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            title='Test review',
            comment='Test feedback',
            status='approved'
        )

    def test_average_rating(self):

        result = rating_summary(self.product)

        self.assertEqual(result['average'], 5.0)
        self.assertEqual(result['count'], 1)

    def test_pending_review_hidden(self):

        self.review.status = 'pending'
        self.review.save()

        self.assertEqual(
            rating_summary(self.product)['count'],
            0
        )

    def test_rejected_review_hidden(self):

        self.review.status = 'rejected'
        self.review.save()

        self.assertEqual(
            rating_summary(self.product)['count'],
            0
        )

    def test_duplicate_review_prevention(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                Review.objects.create(
                    product=self.product,
                    user=self.user,
                    rating=4,
                    title='Duplicate',
                    comment='Duplicate review'
                )

    def test_invalid_rating(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                Review.objects.filter(
                    pk=self.review.pk
                ).update(rating=6)

    def test_unverified_purchase(self):

        self.assertFalse(
            has_verified_purchase(
                self.user,
                self.product
            )
        )

    def test_review_requires_login(self):

        response = self.client.get(
            reverse(
                'reviews:submit',
                args=[self.product.slug]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_unverified_review_submission_blocked(self):

        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'reviews:submit',
                args=[self.product.slug]
            ),
            {
                'rating': 1,
                'title': 'Unauthorized edit',
                'comment': 'Test'
            }
        )

        self.review.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.review.rating, 5)

    def test_duplicate_helpful_vote(self):

        voter = User.objects.create_user(
            username='reviewvoter'
        )

        HelpfulVote.objects.create(
            review=self.review,
            user=voter
        )

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                HelpfulVote.objects.create(
                    review=self.review,
                    user=voter
                )

    def test_self_vote_blocked(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse(
                'reviews:helpful',
                args=[self.review.pk]
            )
        )

        self.assertEqual(
            HelpfulVote.objects.count(),
            0
        )

    def test_rating_distribution(self):

        result = rating_summary(self.product)

        self.assertEqual(
            result['distribution'][0]['percentage'],
            100
        )
