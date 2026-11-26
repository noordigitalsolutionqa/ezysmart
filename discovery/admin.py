from django.contrib import admin

from .models import SearchLog


@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):

    list_display = (
        'query',
        'result_count',
        'created_at'
    )

    list_filter = ('created_at',)

    search_fields = ('query',)

    readonly_fields = (
        'query',
        'result_count',
        'created_at'
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
