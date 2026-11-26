from django.contrib import admin
from django.utils import timezone

from .models import (
    Notification,
    NotificationSettings,
    NotificationPreference
)


@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):

    list_display = (
        'email_enabled',
        'whatsapp_enabled',
        'support_email'
    )

    def has_add_permission(self, request):

        if NotificationSettings.objects.exists():
            return False

        return super().has_add_permission(request)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'event',
        'channel',
        'status',
        'attempts',
        'created_at',
        'sent_at'
    )

    list_filter = (
        'channel',
        'status',
        'event'
    )

    search_fields = (
        'reference',
        'recipient',
        'order__order_number'
    )

    readonly_fields = tuple(
        field.name
        for field in Notification._meta.fields
    )

    actions = [
        'retry_failed',
        'cancel_pending'
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(
        description='Retry failed notifications',
        permissions=['change']
    )
    def retry_failed(self, request, queryset):

        count = queryset.filter(
            status='failed'
        ).update(
            status='pending',
            attempts=0,
            last_error='',
            scheduled_at=timezone.now()
        )

        self.message_user(
            request,
            f'{count} notifications queued for retry.'
        )

    @admin.action(
        description='Cancel pending notifications',
        permissions=['change']
    )
    def cancel_pending(self, request, queryset):

        queryset.filter(
            status='pending'
        ).update(status='cancelled')


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'marketing_email',
        'marketing_whatsapp',
        'abandoned_cart_email',
        'updated_at'
    )

    readonly_fields = tuple(
        field.name
        for field in NotificationPreference._meta.fields
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
