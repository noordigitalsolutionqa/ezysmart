import csv

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import (
    login_required,
    permission_required
)
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.cache import never_cache

from .models import Invoice
from .analytics import accounting_summary


@staff_member_required
@permission_required(
    (
        'accounting.view_invoice',
        'accounting.view_expense',
        'orders.view_order',
        'orders.view_orderitem',
        'procurement.view_purchaseorder',
        'payments.view_refund'
    ),
    raise_exception=True
)
@never_cache
def overview(request):

    return render(
        request,
        'accounting/overview.html',
        accounting_summary()
    )


@login_required
@never_cache
def invoice_detail(request, pk):

    invoices = Invoice.objects.all()

    if not (
        request.user.is_staff
        and request.user.has_perm('accounting.view_invoice')
    ):
        invoices = invoices.filter(
            order__user=request.user
        )

    invoice = get_object_or_404(invoices, pk=pk)

    return render(
        request,
        'accounting/invoice.html',
        {'invoice': invoice}
    )


def safe_csv(value):

    value = str(value)

    if value.lstrip().startswith(
        ('=', '+', '-', '@', '\t', '\r', '\n')
    ):
        return "'" + value

    return value


@staff_member_required
@permission_required(
    'accounting.view_invoice',
    raise_exception=True
)
@never_cache
def export_invoices(request):

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="ezy-invoice-report.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'Invoice Number',
        'Date',
        'Order',
        'Place of Supply',
        'Taxable Value',
        'CGST',
        'SGST',
        'IGST',
        'Grand Total'
    ])

    for invoice in Invoice.objects.select_related(
        'order'
    ).iterator():

        writer.writerow([
            safe_csv(invoice.number),
            invoice.issued_at.date(),
            safe_csv(invoice.order.order_number),
            safe_csv(invoice.place_of_supply),
            invoice.taxable_value,
            invoice.cgst,
            invoice.sgst,
            invoice.igst,
            invoice.grand_total
        ])

    return response
