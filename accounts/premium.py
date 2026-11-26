from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse, NoReverseMatch
from django.views.decorators.cache import never_cache
from django.db.models import Count, Q

from orders.models import Order
from wishlist.models import WishlistItem
from accounts.models import Address


def optional_url(*names):

    for name in names:

        try:
            return reverse(name)

        except NoReverseMatch:
            continue

    return ""


@login_required
@never_cache
def premium_account(request):

    user = request.user

    from accounts.models import Profile
    Profile.objects.get_or_create(user=user)

    orders = Order.objects.filter(
        user=user
    )

    statistics = orders.aggregate(

        total=Count("pk"),

        active=Count(
            "pk",
            filter=Q(
                status__in=[
                    "pending",
                    "confirmed",
                    "processing",
                    "packed",
                    "shipped",
                    "out_for_delivery"
                ]
            )
        ),

        delivered=Count(
            "pk",
            filter=Q(status="delivered")
        )

    )

    recent_orders = orders.order_by(
        "-created_at"
    )[:3]

    addresses = Address.objects.filter(
        user=user
    ).order_by(
        "-is_default",
        "-pk"
    )

    favourite_count = WishlistItem.objects.filter(
        user=user
    ).count()

    display_name = (
        user.get_full_name().strip()
        or user.username
    )

    links = {

        "profile": optional_url(
            "accounts:profile",
            "accounts:profile_edit"
        ),

        "addresses": optional_url(
            "accounts:addresses",
            "accounts:address_list"
        ),

        "address_add": optional_url(
            "accounts:address_add"
        ),

        "orders": optional_url(
            "orders:history",
            "orders:list"
        ),

        "loyalty": optional_url(
            "loyalty:dashboard",
            "loyalty:wallet",
            "loyalty:index"
        ),

        "support": optional_url(
            "support:index",
            "support:home",
            "support:contact"
        ),

        "password": optional_url(
            "accounts:password_change",
            "password_change"
        ),

        "preferences": optional_url(
            "notifications:preferences",
            "accounts:preferences"
        )

    }

    context = {

        "display_name": display_name,

        "avatar_letter":
            display_name[:1].upper(),

        "statistics": statistics,

        "recent_orders": recent_orders,

        "favourite_count": favourite_count,

        "address_count": addresses.count(),

        "default_address": addresses.filter(
            is_default=True
        ).first(),

        "links": links,

    }

    return render(
        request,
        "accounts/premium_dashboard.html",
        context
    )
