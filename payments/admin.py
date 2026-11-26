from django.contrib import admin, messages
from django.db import IntegrityError

from .models import PaymentSettings, PaymentTransaction, Refund
from .services import verify_payment, complete_refund


@admin.register(PaymentSettings)
class PaymentSettingsAdmin(admin.ModelAdmin):

    list_display = (
        'merchant_name',
        'upi_id',
        'upi_enabled'
    )

    def has_add_permission(self, request):

        if PaymentSettings.objects.exists():
            return False

        return super().has_add_permission(request)


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):

    list_display = (
        'order',
        'method',
        'amount',
        'reference',
        'status',
        'created_at'
    )

    list_filter = ('status', 'method')

    search_fields = (
        'reference',
        'order__order_number'
    )

    readonly_fields = (
        'order',
        'method',
        'amount',
        'reference',
        'status',
        'verified_by',
        'verified_at',
        'created_at'
    )

    actions = ['verify_bank_credit', 'reject_payment']

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(
        description='Confirm actual bank credit and verify payment',
        permissions=['change']
    )
    def verify_bank_credit(self, request, queryset):

        for payment in queryset:

            try:
                verify_payment(payment.pk, request.user)

                self.message_user(
                    request,
                    f'{payment.reference}: Verified.'
                )

            except ValueError as error:
                self.message_user(
                    request,
                    str(error),
                    level=messages.ERROR
                )

    @admin.action(
        description='Reject unverified payment references',
        permissions=['change']
    )
    def reject_payment(self, request, queryset):

        count = queryset.filter(
            status='pending'
        ).update(status='rejected')

        self.message_user(
            request,
            f'{count} payment references rejected.'
        )


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):

    list_display = (
        'order',
        'amount',
        'status',
        'reference',
        'created_at'
    )

    readonly_fields = (
        'status',
        'created_at',
        'completed_at'
    )

    actions = ['confirm_refund']

    def get_readonly_fields(self, request, obj=None):

        fields = list(self.readonly_fields)

        if obj and obj.status == 'completed':
            fields += ['order', 'amount', 'reason', 'reference']

        return fields

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(
        description='Confirm refund already transferred to customer',
        permissions=['change']
    )
    def confirm_refund(self, request, queryset):

        for refund in queryset:

            try:
                complete_refund(
                    refund.pk,
                    request.user,
                    refund.reference or ''
                )

                self.message_user(
                    request,
                    'Refund recorded successfully.'
                )

            except (ValueError, IntegrityError) as error:

                self.message_user(
                    request,
                    str(error),
                    level=messages.ERROR
                )
