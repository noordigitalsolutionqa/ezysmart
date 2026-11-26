from django.contrib import admin
from .models import (
    Category,
    Brand,
    Product,
    ProductImage,
    ProductVariant
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'parent',
        'is_active'
    )
    search_fields = ('name',)
    prepopulated_fields = {
        'slug': ('name',)
    }


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    search_fields = ('name',)
    prepopulated_fields = {
        'slug': ('name',)
    }


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'sku',
        'category',
        'price',
        'mrp',
        'stock',
        'is_active',
        'is_featured'
    )

    list_filter = (
        'category',
        'brand',
        'is_active',
        'is_featured',
        'is_new_arrival'
    )

    search_fields = (
        'name',
        'sku',
        'description'
    )

    list_editable = (
        'price',
        'stock',
        'is_active',
        'is_featured'
    )

    prepopulated_fields = {
        'slug': ('name',)
    }

    inlines = [
        ProductImageInline,
        ProductVariantInline
    ]

    readonly_fields = (
        'created_at',
        'updated_at'
    )

    list_per_page = 25


admin.site.site_header = 'EZY SMART SHOP Administration'
admin.site.site_title = 'EZY SMART SHOP'
admin.site.index_title = 'Business Management Dashboard'

