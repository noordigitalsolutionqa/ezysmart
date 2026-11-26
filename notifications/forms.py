from django import forms

from .models import NotificationPreference


class NotificationPreferenceForm(forms.ModelForm):

    class Meta:

        model = NotificationPreference

        fields = [
            'marketing_email',
            'marketing_whatsapp',
            'abandoned_cart_email'
        ]

        labels = {
            'marketing_email': 'Receive promotional emails',
            'marketing_whatsapp': 'Receive WhatsApp offers',
            'abandoned_cart_email': 'Receive shopping bag reminders'
        }
