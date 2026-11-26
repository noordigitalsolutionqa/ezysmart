from django.contrib import admin

from .models import (
    BusinessProfile,
    Invoice,
    InvoiceItem,
    ExpenseCategory,
    Expense
)


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):

    list_display = (
        'business_name',
        'gstin',
        'state',
        'gst_enabled'
    )

    def has_add_permission(self, request):

        if BusinessProfile.objects.exists():
            return False

        return super().has_add_permission(request)


class InvoiceItemInline(admin.TabularInline):

    model = InvoiceItem
    extra = 0
    can_delete = False

    readonly_fields = tuple(
        field.name
        for field in InvoiceItem._meta.fields
        if field.name != 'invoice'
    )

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):

    list_display = (
        'number',
        'order',
        'taxable_value',
        'cgst',
        'sgst',
        'igst',
        'grand_total',
        'issued_at'
    )

    search_fields = (
        'number',
        'order__order_number',
        'customer_name'
    )

    list_filter = ('financial_year', 'issued_at')

    readonly_fields = tuple(
        field.name
        for field in Invoice._meta.fields
    )

    inlines = [InvoiceItemInline]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):

    search_fields = ('name',)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):

    exclude = ('attachment',)

    list_display = (
        'description',
        'category',
        'amount',
        'payment_method',
        'expense_date'
    )

    list_filter = (
        'category',
        'payment_method',
        'expense_date'
    )

    search_fields = (
        'description',
        'reference'
    )

    readonly_fields = (
        'recorded_by',
        'created_at'
    )

    def save_model(self, request, obj, form, change):

        if not change:
            obj.recorded_by = request.user

        super().save_model(request, obj, form, change)

    def has_delete_permission(self, request, obj=None):
        return False
