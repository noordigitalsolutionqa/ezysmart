from django.contrib import admin

from .models import (
    Review,
    ReviewImage,
    HelpfulVote,
    ProductQuestion
)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'user',
        'rating',
        'verified_purchase',
        'status',
        'created_at'
    )

    list_filter = (
        'rating',
        'status',
        'verified_purchase',
        'created_at'
    )

    search_fields = (
        'product__name',
        'user__username',
        'title',
        'comment'
    )

    readonly_fields = (
        'product',
        'user',
        'rating',
        'title',
        'comment',
        'verified_purchase',
        'created_at',
        'updated_at'
    )

    actions = [
        'approve_reviews',
        'reject_reviews'
    ]

    def has_add_permission(self, request):
        return False

    @admin.action(
        description='Approve selected reviews',
        permissions=['change']
    )
    def approve_reviews(self, request, queryset):

        queryset.update(status='approved')

    @admin.action(
        description='Reject selected reviews',
        permissions=['change']
    )
    def reject_reviews(self, request, queryset):

        queryset.update(status='rejected')


@admin.register(HelpfulVote)
class HelpfulVoteAdmin(admin.ModelAdmin):

    list_display = (
        'review',
        'user',
        'created_at'
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ProductQuestion)
class ProductQuestionAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'user',
        'is_approved',
        'created_at'
    )

    list_filter = ('is_approved',)

    search_fields = (
        'product__name',
        'question',
        'answer'
    )

    readonly_fields = (
        'product',
        'user',
        'question',
        'answered_by',
        'created_at'
    )

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):

        if obj.answer.strip():

            obj.answered_by = request.user

        else:

            obj.is_approved = False
            obj.answered_by = None

        super().save_model(request, obj, form, change)
