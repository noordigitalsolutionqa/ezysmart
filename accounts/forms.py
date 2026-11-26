from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Address


class RegisterForm(UserCreationForm):

    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100, required=False)
    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account already exists with this email.'
            )

        return email


class UserUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Email already in use.')

        return email


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['phone', 'date_of_birth']

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            )
        }


class AddressForm(forms.ModelForm):

    class Meta:
        model = Address

        fields = [
            'full_name',
            'phone',
            'address_line1',
            'address_line2',
            'landmark',
            'city',
            'district',
            'state',
            'pincode',
            'address_type',
            'is_default'
        ]
