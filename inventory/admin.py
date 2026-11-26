from django.contrib import admin
from .models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'variant',
        'movement_type',
        'quantity',
        'reference',
        'created_at'
    )

    list_filter = (
        'movement_type',
        'created_at'
    )

    search_fields = (
        'product__name',
        'product__sku',
        'reference'
    )

    readonly_fields = tuple(
        field.name
        for field in StockMovement._meta.fields
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from django.contrib import messages
from .models import StockAdjustment
from .services import apply_adjustment


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'variant',
        'quantity',
        'reason',
        'applied',
        'created_at'
    )

    list_filter = ('reason', 'applied')

    readonly_fields = (
        'applied',
        'created_by',
        'created_at'
    )

    actions = ['apply_selected']

    def save_model(self, request, obj, form, change):

        if not change:
            obj.created_by = request.user

        super().save_model(request, obj, form, change)

    def get_readonly_fields(self, request, obj=None):

        if obj and obj.applied:

            return tuple(
                field.name
                for field in StockAdjustment._meta.fields
            )

        return self.readonly_fields

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(
        description='Apply selected stock adjustments',
        permissions=['change']
    )
    def apply_selected(self, request, queryset):

        for item in queryset:

            try:
                apply_adjustment(item.pk, request.user)

                self.message_user(
                    request,
                    f'{item.product.name}: Stock updated.'
                )

            except ValueError as error:

                self.message_user(
                    request,
                    str(error),
                    level=messages.ERROR
                )
