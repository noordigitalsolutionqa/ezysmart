from django.contrib import admin
from .models import ShippingZone


@admin.register(ShippingZone)
class ShippingZoneAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'state',
        'delivery_charge',
        'free_delivery_above',
        'cod_available',
        'estimated_days',
        'is_active'
    )

    list_editable = (
        'delivery_charge',
        'free_delivery_above',
        'cod_available',
        'is_active'
    )
