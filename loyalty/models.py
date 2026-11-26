import secrets

from django.db import models
from django.conf import settings
from django.db.models import Q, F
from django.core.validators import MinValueValidator

from orders.models import Order


def referral_code():
    return 'EZY' + secrets.token_hex(6).upper()


class LoyaltySettings(models.Model):

    is_enabled = models.BooleanField(default=False)

    referral_reward = models.PositiveIntegerField(
        default=100
    )

    new_customer_reward = models.PositiveIntegerField(
        default=50
    )

    minimum_referral_purchase = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=999,
        validators=[MinValueValidator(0)]
    )

    def __str__(self):
        return 'EZY Rewards Settings'


class RewardWallet(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reward_wallet'
    )

    balance = models.BigIntegerField(default=0)

    lifetime_earned = models.PositiveBigIntegerField(
        default=0
    )

    lifetime_spending = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=0
    )

    referral_code = models.CharField(
        max_length=30,
        unique=True,
        default=referral_code,
        editable=False
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def membership(self):

        if self.lifetime_spending >= 50000:
            return 'Diamond'

        if self.lifetime_spending >= 15000:
            return 'Platinum'

        if self.lifetime_spending >= 5000:
            return 'Gold'

        return 'Silver'

    @property
    def reward_rate(self):

        return {
            'Silver': 1,
            'Gold': 2,
            'Platinum': 3,
            'Diamond': 5
        }[self.membership]

    def __str__(self):
        return f'{self.user.username}: {self.balance} points'


class RewardTransaction(models.Model):

    TYPES = [
        ('purchase', 'Purchase Reward'),
        ('referral', 'Referral Reward'),
        ('welcome', 'Referral Welcome Reward'),
        ('birthday', 'Birthday Reward'),
        ('redeem', 'Reward Redemption'),
        ('reversal', 'Reward Reversal'),
        ('adjustment', 'Manual Adjustment')
    ]

    wallet = models.ForeignKey(
        RewardWallet,
        on_delete=models.PROTECT,
        related_name='transactions'
    )

    transaction_type = models.CharField(
        max_length=30,
        choices=TYPES
    )

    points = models.BigIntegerField()

    reference = models.CharField(
        max_length=150,
        unique=True
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    description = models.CharField(max_length=250)

    balance_after = models.BigIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        ordering = ['-created_at']

        constraints = [
            models.CheckConstraint(
                condition=~Q(points=0),
                name='reward_transaction_nonzero'
            )
        ]

    def __str__(self):
        return f'{self.reference}: {self.points}'


class PurchaseReward(models.Model):

    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name='purchase_reward'
    )

    wallet = models.ForeignKey(
        RewardWallet,
        on_delete=models.PROTECT
    )

    eligible_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    points = models.PositiveBigIntegerField()

    reversed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)


class Referral(models.Model):

    referrer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='sent_referrals'
    )

    referred_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='received_referral'
    )

    qualifying_order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    rewarded = models.BooleanField(default=False)

    reversed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        constraints = [
            models.CheckConstraint(
                condition=~Q(referrer=F('referred_user')),
                name='prevent_self_referral'
            )
        ]

    def __str__(self):
        return (
            f'{self.referrer.username} → '
            f'{self.referred_user.username}'
        )
