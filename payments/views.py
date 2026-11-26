import re

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.db import transaction, IntegrityError

from orders.models import Order
from .models import PaymentSettings, PaymentTransaction
from .upi import generate_upi_uri, generate_qr


def get_merchant():

    return PaymentSettings.objects.filter(
        upi_enabled=True
    ).exclude(upi_id='').order_by('pk').first()


@login_required
def payment_page(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    merchant = get_merchant()

    if (
        not merchant
        or order.payment_method != 'upi'
        or order.status != 'pending'
        or order.payment_status != 'unpaid'
    ):
        return redirect('orders:detail', number=number)

    return render(request, 'payments/upi.html', {
        'order': order,
        'merchant': merchant,
        'upi_uri': generate_upi_uri(merchant, order),
        'transactions': order.transactions.all()
    })


@login_required
def payment_qr(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user,
        payment_method='upi',
        status='pending',
        payment_status='unpaid'
    )

    merchant = get_merchant()

    if not merchant:
        return HttpResponse(status=404)

    response = HttpResponse(
        generate_qr(generate_upi_uri(merchant, order)),
        content_type='image/png'
    )

    response['Cache-Control'] = 'private, no-store'

    return response


@login_required
@require_POST
def submit_reference(request, number):

    reference = request.POST.get(
        'reference', ''
    ).strip().upper()

    if not re.fullmatch(r'[A-Z0-9]{6,35}', reference):
        messages.error(request, 'Enter a valid transaction reference.')
        return redirect('payments:upi', number=number)

    try:

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                order_number=number,
                user=request.user,
                payment_method='upi',
                status='pending',
                payment_status='unpaid'
            )

            if order.transactions.filter(status='pending').exists():
                messages.error(
                    request,
                    'A payment is already awaiting verification.'
                )

                return redirect('payments:upi', number=number)

            PaymentTransaction.objects.create(
                order=order,
                amount=order.total,
                method='upi',
                reference=reference
            )

    except IntegrityError:

        messages.error(
            request,
            'This transaction reference cannot be accepted.'
        )

        return redirect('payments:upi', number=number)

    messages.success(
        request,
        'Payment reference submitted. Awaiting verification.'
    )

    return redirect('payments:upi', number=number)
