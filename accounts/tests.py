from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Address, Profile


class AccountTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testcustomer',
            password='TestPass-83921!'
        )

        self.other = User.objects.create_user(
            username='othercustomer',
            password='TestPass-83921!'
        )

    def test_login_page(self):
        response = self.client.get(
            reverse('accounts:login')
        )
        self.assertEqual(response.status_code, 200)

    def test_register_page(self):
        response = self.client.get(
            reverse('accounts:register')
        )
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        response = self.client.get(
            reverse('accounts:dashboard')
        )
        self.assertEqual(response.status_code, 302)

    def test_customer_dashboard(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('accounts:dashboard')
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Profile.objects.filter(user=self.user).exists()
        )

    def test_address_access_protection(self):

        address = Address.objects.create(
            user=self.other,
            full_name='Other User',
            phone='9876543210',
            address_line1='Sample Address',
            city='Kozhikode',
            district='Kozhikode',
            pincode='673001'
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'accounts:address_edit',
                args=[address.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

        response = self.client.post(
            reverse(
                'accounts:address_delete',
                args=[address.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Address.objects.filter(pk=address.pk).exists()
        )
