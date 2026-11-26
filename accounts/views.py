from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction

from .models import Profile, Address
from .forms import (
    RegisterForm,
    UserUpdateForm,
    ProfileForm,
    AddressForm
)


def register(request):

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        with transaction.atomic():
            user = form.save()
            Profile.objects.get_or_create(user=user)

        login(request, user)

        messages.success(
            request,
            'Welcome to Ezy Smart Shop!'
        )

        return redirect('accounts:dashboard')

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


@login_required
def dashboard(request):

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        'accounts/dashboard.html',
        {
            'profile': profile,
            'addresses': request.user.addresses.all()
        }
    )


@login_required
def edit_profile(request):

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    user_form = UserUpdateForm(
        request.POST or None,
        instance=request.user
    )

    profile_form = ProfileForm(
        request.POST or None,
        instance=profile
    )

    if request.method == 'POST':

        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():
                user_form.save()
                profile_form.save()

            messages.success(request, 'Profile updated.')

            return redirect('accounts:dashboard')

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form
        }
    )


@login_required
def address_save(request, pk=None):

    address = None

    if pk is not None:
        address = get_object_or_404(
            Address,
            pk=pk,
            user=request.user
        )

    form = AddressForm(
        request.POST or None,
        instance=address
    )

    if request.method == 'POST' and form.is_valid():

        with transaction.atomic():

            item = form.save(commit=False)
            item.user = request.user

            existing = Address.objects.filter(
                user=request.user
            )

            if not existing.exclude(pk=item.pk).exists():
                item.is_default = True

            if item.is_default:
                existing.exclude(pk=item.pk).update(
                    is_default=False
                )

            item.save()

        messages.success(request, 'Delivery address saved.')

        return redirect('accounts:dashboard')

    return render(
        request,
        'accounts/address.html',
        {'form': form}
    )


@login_required
@require_POST
def delete_address(request, pk):

    address = get_object_or_404(
        Address,
        pk=pk,
        user=request.user
    )

    with transaction.atomic():

        was_default = address.is_default
        address.delete()

        if was_default:
            replacement = request.user.addresses.first()

            if replacement:
                replacement.is_default = True
                replacement.save(update_fields=['is_default'])

    messages.success(request, 'Address removed.')

    return redirect('accounts:dashboard')
