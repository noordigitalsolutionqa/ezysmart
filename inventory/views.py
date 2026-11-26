from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.views.decorators.cache import never_cache

from .analytics import inventory_summary


@staff_member_required
@permission_required(
    (
        'products.view_product',
        'products.view_productvariant',
        'procurement.view_supplier',
        'procurement.view_purchaseorder',
        'procurement.view_supplierpayment',
    ),
    raise_exception=True
)
@never_cache
def overview(request):

    return render(
        request,
        'inventory/overview.html',
        inventory_summary()
    )
