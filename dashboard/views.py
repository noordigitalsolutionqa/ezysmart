from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.views.decorators.cache import never_cache

from .services import get_dashboard_data


@staff_member_required
@permission_required(
    (
        'orders.view_order',
        'products.view_product',
        'products.view_productvariant',
        'products.view_category',
        'auth.view_user',
        'payments.view_paymenttransaction',
        'payments.view_refund',
        'orders.view_returnrequest',
    ),
    raise_exception=True
)
@never_cache
def index(request):

    context = get_dashboard_data()

    return render(
        request,
        'dashboard/index.html',
        context
    )
