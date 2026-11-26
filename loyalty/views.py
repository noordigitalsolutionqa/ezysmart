from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.db import IntegrityError

from .models import LoyaltySettings, Referral
from .services import get_wallet, register_referral


@login_required
@never_cache
def dashboard(request):

    settings = LoyaltySettings.objects.first()

    enabled = bool(settings and settings.is_enabled)

    wallet = get_wallet(request.user) if enabled else None

    return render(
        request,
        'loyalty/dashboard.html',
        {
            'wallet': wallet,
            'enabled': enabled,
            'transactions': (
                wallet.transactions.all()[:50]
                if wallet else []
            ),
            'referrals': Referral.objects.filter(
                referrer=request.user,
                rewarded=True,
                reversed=False
            ).count()
        }
    )


@login_required
@require_POST
def apply_referral(request):

    code = request.POST.get('code', '').strip()

    if not code or len(code) > 30:

        messages.error(request, 'Invalid referral code.')

        return redirect('loyalty:dashboard')

    try:

        register_referral(request.user, code)

        messages.success(
            request,
            'Referral code registered successfully.'
        )

    except (ValueError, IntegrityError) as error:

        messages.error(
            request,
            str(error) if isinstance(error, ValueError)
            else 'Referral could not be registered.'
        )

    return redirect('loyalty:dashboard')
