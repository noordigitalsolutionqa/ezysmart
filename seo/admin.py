from django.contrib import admin

from .models import (
    SEOSettings,
    DailyTraffic,
    ProductTraffic
)


@admin.register(SEOSettings)
class SEOSettingsAdmin(admin.ModelAdmin):

    list_display = (
        'site_name',
        'analytics_enabled'
    )

    def has_add_permission(self, request):

        if SEOSettings.objects.exists():
            return False

        return super().has_add_permission(request)


class ReadOnlyTrafficAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(DailyTraffic)
class DailyTrafficAdmin(ReadOnlyTrafficAdmin):

    list_display = (
        'date',
        'page_views',
        'sessions',
        'product_views',
        'search_views'
    )

    list_filter = ('date',)


@admin.register(ProductTraffic)
class ProductTrafficAdmin(ReadOnlyTrafficAdmin):

    list_display = (
        'product',
        'date',
        'views'
    )

    list_filter = ('date',)

    search_fields = ('product__name',)
