from django.contrib import admin, messages

from .models import Order, OrderItem, OrderEvent, ReturnRequest
from .lifecycle import change_status, process_return


class OrderItemInline(admin.TabularInline):

    model = OrderItem
    extra = 0
    can_delete = False

    readonly_fields = (
        'product', 'variant', 'product_name',
        'sku', 'size', 'color',
        'price', 'quantity', 'total'
    )

    def has_add_permission(self, request, obj=None):
        return False


class OrderEventInline(admin.TabularInline):

    model = OrderEvent
    extra = 0
    can_delete = False

    readonly_fields = (
        'previous_status',
        'new_status',
        'note',
        'performed_by',
        'created_at'
    )

    def has_add_permission(self, request, obj=None):
        return False


def make_order_action(status, label):

    def action(modeladmin, request, queryset):

        for order in queryset:

            try:
                change_status(
                    order.pk,
                    status,
                    request.user
                )

                modeladmin.message_user(
                    request,
                    f'{order.order_number}: {label}'
                )

            except ValueError as error:

                modeladmin.message_user(
                    request,
                    f'{order.order_number}: {error}',
                    level=messages.ERROR
                )

    action.__name__ = f'mark_{status}'
    action.short_description = label

    return action


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'order_number',
        'full_name',
        'total',
        'status',
        'payment_status',
        'created_at'
    )

    list_filter = (
        'status',
        'payment_status',
        'state',
        'created_at'
    )

    search_fields = (
        'order_number',
        'full_name',
        'phone',
        'email',
        'tracking_number'
    )

    inlines = [OrderItemInline, OrderEventInline]

    readonly_fields = tuple(
        field.name
        for field in Order._meta.fields
        if field.name not in (
            'courier_name',
            'tracking_number'
        )
    )

    actions = [
        make_order_action('confirmed', 'Confirm orders'),
        make_order_action('processing', 'Start processing'),
        make_order_action('packed', 'Mark as packed'),
        make_order_action('shipped', 'Mark as shipped'),
        make_order_action(
            'out_for_delivery',
            'Mark out for delivery'
        ),
        make_order_action('delivered', 'Mark delivered'),
        make_order_action('cancelled', 'Cancel and restore stock'),
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


def make_return_action(status, label, restock=False):

    def action(modeladmin, request, queryset):

        for item in queryset:

            try:
                process_return(
                    item.pk,
                    status,
                    request.user,
                    restock=restock
                )

                modeladmin.message_user(request, label)

            except ValueError as error:

                modeladmin.message_user(
                    request,
                    str(error),
                    level=messages.ERROR
                )

    action.__name__ = f'return_{status}_{restock}'
    action.short_description = label

    return action


@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):

    list_display = (
        'order',
        'status',
        'restock',
        'created_at'
    )

    list_filter = ('status', 'restock')

    readonly_fields = (
        'order',
        'reason',
        'status',
        'restock',
        'created_at',
        'updated_at'
    )

    actions = [
        make_return_action('approved', 'Approve return'),
        make_return_action('rejected', 'Reject return'),
        make_return_action('received', 'Confirm product received'),
        make_return_action(
            'completed',
            'Complete return WITHOUT restocking'
        ),
        make_return_action(
            'completed',
            'Complete return AND restore stock',
            True
        ),
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from payments.services import record_cod_payment


@admin.action(
    description='Confirm COD funds received',
    permissions=['change']
)
def reconcile_cod(modeladmin, request, queryset):

    for order in queryset:

        try:
            record_cod_payment(order.pk, request.user)

            modeladmin.message_user(
                request,
                f'{order.order_number}: COD payment recorded.'
            )

        except ValueError as error:

            modeladmin.message_user(
                request,
                str(error),
                level=messages.ERROR
            )


OrderAdmin.actions = [
    *OrderAdmin.actions,
    reconcile_cod
]


from accounting.services import issue_invoice
from django.db import IntegrityError, OperationalError


@admin.action(
    description='Generate GST tax invoice',
    permissions=['change']
)
def generate_tax_invoice(modeladmin, request, queryset):

    for order in queryset:

        try:

            invoice = issue_invoice(
                order.pk,
                request.user
            )

            modeladmin.message_user(
                request,
                f'Invoice generated: {invoice.number}'
            )

        except (ValueError, IntegrityError, OperationalError) as error:

            modeladmin.message_user(
                request,
                str(error),
                level=messages.ERROR
            )


OrderAdmin.actions = [
    *OrderAdmin.actions,
    generate_tax_invoice
]


from loyalty.services import (
    award_purchase,
    reverse_purchase_reward
)
from django.contrib import admin, messages
from django.db import IntegrityError, OperationalError


@admin.action(
    description='Award EZY purchase rewards',
    permissions=['change']
)
def award_loyalty_points(modeladmin, request, queryset):

    for order in queryset:

        try:

            reward = award_purchase(
                order.pk,
                request.user
            )

            modeladmin.message_user(
                request,
                f'{order.order_number}: Reward record contains {reward.points} points.'
            )

        except (ValueError, IntegrityError, OperationalError) as error:

            modeladmin.message_user(
                request,
                str(error),
                level=messages.ERROR
            )


@admin.action(
    description='Reverse rewards for returned orders',
    permissions=['change']
)
def reverse_loyalty_points(modeladmin, request, queryset):

    for order in queryset:

        try:

            reverse_purchase_reward(
                order.pk,
                request.user
            )

            modeladmin.message_user(
                request,
                f'{order.order_number}: Reward reversal checked.'
            )

        except (ValueError, IntegrityError, OperationalError) as error:

            modeladmin.message_user(
                request,
                str(error),
                level=messages.ERROR
            )


OrderAdmin.actions = [
    *OrderAdmin.actions,
    award_loyalty_points,
    reverse_loyalty_points
]


from django.urls import reverse
from django.utils.html import format_html


@admin.display(description='WhatsApp')
def whatsapp_message(self, obj):

    return format_html(
        '<a href="{}">Send Message</a>',
        reverse(
            'notifications:whatsapp',
            args=[obj.order_number]
        )
    )


OrderAdmin.whatsapp_message = whatsapp_message

OrderAdmin.list_display = (
    *OrderAdmin.list_display,
    'whatsapp_message'
)
