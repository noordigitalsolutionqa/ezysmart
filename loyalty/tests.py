from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import (
    LoyaltySettings,
    RewardTransaction,
    Referral
)

from .services import (
    get_wallet,
    record_points,
    register_referral
)


class LoyaltyTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='rewardcustomer'
        )

        self.friend = User.objects.create_user(
            username='rewardfriend'
        )

        self.wallet = get_wallet(self.user)

        LoyaltySettings.objects.create(
            is_enabled=True
        )

    def test_wallet_creation(self):

        self.assertEqual(self.wallet.balance, 0)

    def test_unique_wallet(self):

        second = get_wallet(self.user)

        self.assertEqual(second.pk, self.wallet.pk)

    def test_default_membership(self):

        self.assertEqual(
            self.wallet.membership,
            'Silver'
        )

    def test_gold_membership(self):

        self.wallet.lifetime_spending = 5000

        self.assertEqual(
            self.wallet.membership,
            'Gold'
        )

    def test_diamond_membership(self):

        self.wallet.lifetime_spending = 50000

        self.assertEqual(
            self.wallet.reward_rate,
            5
        )

    def test_credit_points(self):

        record_points(
            self.wallet.pk,
            100,
            'adjustment',
            'TEST-CREDIT',
            'Test reward'
        )

        self.wallet.refresh_from_db()

        self.assertEqual(self.wallet.balance, 100)

    def test_duplicate_credit_prevention(self):

        for _ in range(2):

            record_points(
                self.wallet.pk,
                100,
                'adjustment',
                'TEST-DUPLICATE',
                'Test reward'
            )

        self.wallet.refresh_from_db()

        self.assertEqual(self.wallet.balance, 100)

        self.assertEqual(
            RewardTransaction.objects.count(),
            1
        )

    def test_insufficient_balance(self):

        with self.assertRaises(ValueError):

            record_points(
                self.wallet.pk,
                -100,
                'redeem',
                'TEST-REDEEM',
                'Test redemption'
            )

    def test_self_referral_blocked(self):

        with self.assertRaises(ValueError):

            register_referral(
                self.user,
                self.wallet.referral_code
            )

    def test_valid_referral(self):

        register_referral(
            self.friend,
            self.wallet.referral_code
        )

        self.assertTrue(
            Referral.objects.filter(
                referrer=self.user,
                referred_user=self.friend
            ).exists()
        )

    def test_duplicate_referral(self):

        register_referral(
            self.friend,
            self.wallet.referral_code
        )

        with self.assertRaises(ValueError):

            register_referral(
                self.friend,
                self.wallet.referral_code
            )

    def test_dashboard_requires_login(self):

        response = self.client.get(
            reverse('loyalty:dashboard')
        )

        self.assertEqual(response.status_code, 302)

    def test_customer_dashboard(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('loyalty:dashboard')
        )

        self.assertEqual(response.status_code, 200)
