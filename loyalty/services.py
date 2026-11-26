from decimal import Decimal, ROUND_DOWN

from django.db import transaction
from django.db.models import F
from django.contrib.auth import get_user_model

from orders.models import Order

from .models import (
    LoyaltySettings,
    RewardWallet,
    RewardTransaction,
    PurchaseReward,
    Referral
)


def get_wallet(user):

    wallet, _ = RewardWallet.objects.get_or_create(
        user=user
    )

    return wallet


def require_permission(actor):

    if not actor.is_active or not actor.has_perm(
        'loyalty.add_rewardtransaction'
    ):
        raise ValueError('Access denied.')


@transaction.atomic
def record_points(
    wallet_id,
    points,
    kind,
    reference,
    description,
    order=None
):

    if not isinstance(points, int) or points == 0:
        raise ValueError('Invalid points amount.')

    wallet = RewardWallet.objects.select_for_update().get(
        pk=wallet_id
    )

    existing = RewardTransaction.objects.filter(
        reference=reference
    ).first()

    if existing:

        if (
            existing.wallet_id != wallet_id
            or existing.points != points
            or existing.transaction_type != kind
        ):
            raise ValueError('Conflicting reward reference.')

        return existing

    if kind == 'redeem' and wallet.balance + points < 0:
        raise ValueError('Insufficient reward points.')

    updates = {
        'balance': F('balance') + points
    }

    if points > 0:

        updates['lifetime_earned'] = (
            F('lifetime_earned') + points
        )

    RewardWallet.objects.filter(
        pk=wallet.pk
    ).update(**updates)

    wallet.refresh_from_db()

    return RewardTransaction.objects.create(
        wallet=wallet,
        transaction_type=kind,
        points=points,
        reference=reference,
        description=description,
        order=order,
        balance_after=wallet.balance
    )


@transaction.atomic
def award_purchase(order_id, actor):

    require_permission(actor)

    settings = LoyaltySettings.objects.filter(
        is_enabled=True
    ).first()

    if not settings:
        raise ValueError('Loyalty programme is disabled.')

    order = Order.objects.select_for_update().get(
        pk=order_id
    )

    existing = PurchaseReward.objects.filter(
        order=order
    ).first()

    if existing:
        return existing

    if order.status != 'delivered':
        raise ValueError('Order must be delivered.')

    if order.payment_status != 'paid':
        raise ValueError('Order payment must be verified.')

    wallet = get_wallet(order.user)

    wallet = RewardWallet.objects.select_for_update().get(
        pk=wallet.pk
    )

    eligible = max(
        Decimal('0.00'),
        order.subtotal - order.discount
    )

    points = int(
        (
            eligible * Decimal(wallet.reward_rate)
            / Decimal('100')
        ).quantize(
            Decimal('1'),
            rounding=ROUND_DOWN
        )
    )

    reward = PurchaseReward.objects.create(
        order=order,
        wallet=wallet,
        eligible_amount=eligible,
        points=points
    )

    if points > 0:

        record_points(
            wallet.pk,
            points,
            'purchase',
            f'PURCHASE-{order.order_number}',
            'Reward for completed purchase',
            order
        )

    RewardWallet.objects.filter(
        pk=wallet.pk
    ).update(
        lifetime_spending=F('lifetime_spending') + eligible
    )

    award_referral(order, eligible, settings)

    return reward


def award_referral(order, eligible, settings):

    referral = Referral.objects.select_for_update().filter(
        referred_user=order.user,
        rewarded=False
    ).first()

    if not referral:
        return

    if eligible < settings.minimum_referral_purchase:
        return

    referrer_wallet = get_wallet(referral.referrer)
    customer_wallet = get_wallet(order.user)

    if settings.referral_reward:

        record_points(
            referrer_wallet.pk,
            settings.referral_reward,
            'referral',
            f'REFERRAL-{referral.pk}',
            'Successful customer referral',
            order
        )

    if settings.new_customer_reward:

        record_points(
            customer_wallet.pk,
            settings.new_customer_reward,
            'welcome',
            f'WELCOME-{referral.pk}',
            'Referral welcome reward',
            order
        )

    referral.rewarded = True
    referral.qualifying_order = order

    referral.save(
        update_fields=['rewarded', 'qualifying_order']
    )


@transaction.atomic
def register_referral(user, code):

    if not LoyaltySettings.objects.filter(
        is_enabled=True
    ).exists():

        raise ValueError('Loyalty programme is disabled.')

    get_user_model().objects.select_for_update().get(
        pk=user.pk
    )

    if Order.objects.filter(user=user).exists():

        raise ValueError(
            'Referral codes must be registered before purchasing.'
        )

    if Referral.objects.filter(
        referred_user=user
    ).exists():

        raise ValueError('Referral already registered.')

    wallet = RewardWallet.objects.filter(
        referral_code=code.strip().upper()
    ).first()

    if not wallet:
        raise ValueError('Invalid referral code.')

    if wallet.user_id == user.pk:
        raise ValueError('You cannot refer yourself.')

    if not wallet.user.is_active:
        raise ValueError('Referral account is inactive.')

    return Referral.objects.create(
        referrer=wallet.user,
        referred_user=user
    )


@transaction.atomic
def reverse_purchase_reward(order_id, actor):

    require_permission(actor)

    order = Order.objects.select_for_update().get(
        pk=order_id
    )

    if order.status not in ('returned', 'cancelled'):
        raise ValueError('Order is not returned or cancelled.')

    reward = PurchaseReward.objects.select_for_update().filter(
        order=order
    ).first()

    if not reward or reward.reversed:
        return

    if reward.points:

        record_points(
            reward.wallet_id,
            -reward.points,
            'reversal',
            f'REVERSE-{order.order_number}',
            'Purchase reward reversed',
            order
        )

    RewardWallet.objects.filter(
        pk=reward.wallet_id
    ).update(
        lifetime_spending=(
            F('lifetime_spending') - reward.eligible_amount
        )
    )

    referral = Referral.objects.select_for_update().filter(
        qualifying_order=order,
        rewarded=True,
        reversed=False
    ).first()

    if referral:

        transactions = RewardTransaction.objects.filter(
            order=order,
            transaction_type__in=['referral', 'welcome']
        )

        for entry in transactions:

            record_points(
                entry.wallet_id,
                -entry.points,
                'reversal',
                f'REVERSE-{entry.reference}',
                'Referral reward reversed',
                order
            )

        referral.reversed = True
        referral.save(update_fields=['reversed'])

    reward.reversed = True
    reward.save(update_fields=['reversed'])
