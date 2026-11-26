from django.contrib import admin

from .models import (
    LoyaltySettings,
    RewardWallet,
    RewardTransaction,
    PurchaseReward,
    Referral
)


class ReadOnlyAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LoyaltySettings)
class LoyaltySettingsAdmin(admin.ModelAdmin):

    list_display = (
        'is_enabled',
        'referral_reward',
        'new_customer_reward',
        'minimum_referral_purchase'
    )

    def has_add_permission(self, request):

        if LoyaltySettings.objects.exists():
            return False

        return super().has_add_permission(request)


@admin.register(RewardWallet)
class RewardWalletAdmin(ReadOnlyAdmin):

    list_display = (
        'user',
        'balance',
        'membership',
        'lifetime_earned',
        'lifetime_spending',
        'referral_code'
    )

    search_fields = (
        'user__username',
        'user__email',
        'referral_code'
    )


@admin.register(RewardTransaction)
class RewardTransactionAdmin(ReadOnlyAdmin):

    list_display = (
        'wallet',
        'transaction_type',
        'points',
        'balance_after',
        'reference',
        'created_at'
    )

    list_filter = (
        'transaction_type',
        'created_at'
    )

    search_fields = (
        'wallet__user__username',
        'reference'
    )


@admin.register(PurchaseReward)
class PurchaseRewardAdmin(ReadOnlyAdmin):

    list_display = (
        'order',
        'wallet',
        'eligible_amount',
        'points',
        'reversed',
        'created_at'
    )


@admin.register(Referral)
class ReferralAdmin(ReadOnlyAdmin):

    list_display = (
        'referrer',
        'referred_user',
        'rewarded',
        'reversed',
        'created_at'
    )

    list_filter = ('rewarded', 'reversed')
