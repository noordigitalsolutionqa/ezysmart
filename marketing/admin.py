from django.contrib import admin

from .models import Coupon, CouponRedemption, Banner


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):

    list_display = (
        'code',
        'name',
        'discount_type',
        'discount_value',
        'minimum_purchase',
        'redemption_count',
        'expires_at',
        'is_active'
    )

    list_filter = (
        'discount_type',
        'is_active',
        'first_order_only'
    )

    search_fields = (
        'code',
        'name'
    )

    filter_horizontal = (
        'categories',
        'products'
    )

    readonly_fields = ('created_at',)

    actions = [
        'activate_coupons',
        'deactivate_coupons'
    ]

    @admin.display(description='Times Used')
    def redemption_count(self, obj):
        return obj.redemptions.count()

    @admin.action(description='Activate selected coupons')
    def activate_coupons(self, request, queryset):

        queryset.update(is_active=True)

    @admin.action(description='Deactivate selected coupons')
    def deactivate_coupons(self, request, queryset):

        queryset.update(is_active=False)


@admin.register(CouponRedemption)
class CouponRedemptionAdmin(admin.ModelAdmin):

    list_display = (
        'code_snapshot',
        'user',
        'order',
        'discount',
        'created_at'
    )

    search_fields = (
        'code_snapshot',
        'user__username',
        'order__order_number'
    )

    readonly_fields = tuple(
        field.name
        for field in CouponRedemption._meta.fields
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'priority',
        'starts_at',
        'expires_at',
        'is_active'
    )

    list_filter = ('is_active',)

    search_fields = ('title',)

    list_editable = (
        'priority',
        'is_active'
    )
