from django.contrib import admin

from .models import (
    AssistantSettings,
    KnowledgeEntry
)


@admin.register(AssistantSettings)
class AssistantSettingsAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'is_enabled'
    )

    def has_add_permission(self, request):

        if AssistantSettings.objects.exists():
            return False

        return super().has_add_permission(request)


@admin.register(KnowledgeEntry)
class KnowledgeEntryAdmin(admin.ModelAdmin):

    list_display = (
        'question',
        'priority',
        'is_active',
        'created_at'
    )

    list_filter = ('is_active',)

    search_fields = (
        'question',
        'keywords',
        'answer'
    )

    list_editable = (
        'priority',
        'is_active'
    )

    readonly_fields = ('created_at',)
