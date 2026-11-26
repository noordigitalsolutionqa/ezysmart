from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from .models import (
    Supplier,
    PurchaseOrder,
    PurchaseItem,
    SupplierPayment
)

from .services import (
    confirm_purchase,
    receive_purchase,
    cancel_purchase,
    record_supplier_payment
)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'contact_person',
        'phone',
        'city',
        'state',
        'is_active'
    )

    search_fields = (
        'name',
        'phone',
        'email',
        'gstin'
    )

    list_filter = ('state', 'is_active')


class PurchaseItemInline(admin.TabularInline):

    model = PurchaseItem
    extra = 1

    def has_add_permission(self, request, obj=None):
        return obj is None or obj.status == 'draft'

    def has_change_permission(self, request, obj=None):
        return obj is None or obj.status == 'draft'

    def has_delete_permission(self, request, obj=None):
        return obj is None or obj.status == 'draft'


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):

    list_display = (
        'number',
        'supplier',
        'status',
        'total',
        'amount_paid',
        'balance_due',
        'created_at'
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'number',
        'supplier__name',
        'supplier_invoice'
    )

    inlines = [PurchaseItemInline]

    readonly_fields = (
        'number',
        'status',
        'subtotal',
        'total',
        'amount_paid',
        'created_by',
        'created_at',
        'received_at'
    )

    actions = [
        'confirm_orders',
        'receive_orders',
        'cancel_orders'
    ]

    def get_readonly_fields(self, request, obj=None):

        fields = list(self.readonly_fields)

        if obj and obj.status != 'draft':

            fields += [
                'supplier',
                'shipping_cost',
                'expected_delivery',
                'supplier_invoice'
            ]

        return fields

    def save_model(self, request, obj, form, change):

        if not change:
            obj.created_by = request.user

        super().save_model(request, obj, form, change)

    def has_delete_permission(self, request, obj=None):
        return False

    def run_action(self, request, queryset, service):

        for purchase in queryset:

            try:
                service(purchase.pk, request.user)

                self.message_user(
                    request,
                    f'{purchase.number}: Successfully processed.'
                )

            except (ValueError, ValidationError, IntegrityError) as error:

                self.message_user(
                    request,
                    str(error),
                    level=messages.ERROR
                )

    @admin.action(
        description='Confirm purchase orders',
        permissions=['change']
    )
    def confirm_orders(self, request, queryset):
        self.run_action(request, queryset, confirm_purchase)

    @admin.action(
        description='Receive merchandise and increase stock',
        permissions=['change']
    )
    def receive_orders(self, request, queryset):
        self.run_action(request, queryset, receive_purchase)

    @admin.action(
        description='Cancel purchase orders',
        permissions=['change']
    )
    def cancel_orders(self, request, queryset):
        self.run_action(request, queryset, cancel_purchase)


@admin.register(SupplierPayment)
class SupplierPaymentAdmin(admin.ModelAdmin):

    list_display = (
        'purchase',
        'amount',
        'method',
        'reference',
        'created_at'
    )

    search_fields = ('reference', 'purchase__number')

    readonly_fields = ('recorded_by', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
