from django.contrib import admin
from .models import Profile, Address


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'phone',
        'created_at'
    )

    search_fields = (
        'user__username',
        'user__email',
        'phone'
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):

    list_display = (
        'full_name',
        'user',
        'city',
        'district',
        'state',
        'pincode',
        'is_default'
    )

    search_fields = (
        'full_name',
        'phone',
        'pincode',
        'city'
    )

    list_filter = (
        'state',
        'district',
        'address_type',
        'is_default'
    )
