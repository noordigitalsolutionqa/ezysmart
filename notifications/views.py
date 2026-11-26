from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import (
    login_required,
    permission_required
)

from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.cache import never_cache
from django.contrib import messages

from orders.models import Order

from .models import (
    NotificationPreference,
    NotificationSettings
)

from .forms import NotificationPreferenceForm
from .whatsapp import order_whatsapp_link


@login_required
@never_cache
def preferences(request):

    preference, _ = NotificationPreference.objects.get_or_create(
        user=request.user
    )

    form = NotificationPreferenceForm(
        request.POST if request.method == 'POST' else None,
        instance=preference
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Communication preferences updated.'
        )

        return redirect('notifications:preferences')

    return render(
        request,
        'notifications/preferences.html',
        {'form': form}
    )


@staff_member_required
@permission_required(
    'orders.view_order',
    raise_exception=True
)
@never_cache
def whatsapp_order(request, number):

    order = get_object_or_404(
        Order,
        order_number=number
    )

    config = NotificationSettings.objects.first()

    if not config or not config.whatsapp_enabled:

        messages.error(
            request,
            'WhatsApp messaging is disabled.'
        )

        return redirect('admin:orders_order_changelist')

    event = (
        'order_created'
        if order.status == 'pending'
        else order.status
    )

    try:

        link = order_whatsapp_link(
            order,
            event
        )

    except ValueError as error:

        messages.error(request, str(error))

        return redirect('admin:orders_order_changelist')

    return render(
        request,
        'notifications/whatsapp.html',
        {
            'order': order,
            'whatsapp_link': link
        }
    )
