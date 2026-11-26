from io import BytesIO

from PIL import Image

from django.test import TestCase, SimpleTestCase
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password

from .validators import validate_store_image


class SecurityConfigurationTests(SimpleTestCase):

    def test_session_httponly(self):

        self.assertTrue(
            settings.SESSION_COOKIE_HTTPONLY
        )

    def test_clickjacking_protection(self):

        self.assertEqual(
            settings.X_FRAME_OPTIONS,
            'DENY'
        )

    def test_csrf_middleware(self):

        self.assertIn(
            'django.middleware.csrf.CsrfViewMiddleware',
            settings.MIDDLEWARE
        )

    def test_axes_enabled(self):

        self.assertIn(
            'axes',
            settings.INSTALLED_APPS
        )

    def test_argon2_password(self):

        encoded = make_password(
            'Temporary-Test-Password-123!'
        )

        self.assertTrue(
            encoded.startswith('argon2$')
        )

    def test_invalid_image_extension(self):

        file = SimpleUploadedFile(
            'malicious.html',
            b'<script>alert(1)</script>'
        )

        with self.assertRaises(ValidationError):

            validate_store_image(file)

    def test_fake_image(self):

        file = SimpleUploadedFile(
            'fake.png',
            b'Not an image'
        )

        with self.assertRaises(ValidationError):

            validate_store_image(file)

    def test_valid_image(self):

        buffer = BytesIO()

        Image.new(
            'RGB',
            (100, 100)
        ).save(
            buffer,
            format='PNG'
        )

        file = SimpleUploadedFile(
            'valid.png',
            buffer.getvalue(),
            content_type='image/png'
        )

        validate_store_image(file)

    def test_oversized_image(self):

        file = SimpleUploadedFile(
            'large.png',
            b'0' * (6 * 1024 * 1024)
        )

        with self.assertRaises(ValidationError):

            validate_store_image(file)


class SecurityResponseTests(TestCase):

    def test_security_headers(self):

        response = self.client.get('/robots.txt')

        self.assertEqual(
            response['X-Content-Type-Options'],
            'nosniff'
        )

        self.assertIn(
            'Permissions-Policy',
            response
        )

    def test_content_security_policy(self):

        response = self.client.get('/robots.txt')

        self.assertIn(
            'Content-Security-Policy-Report-Only',
            response
        )

    def test_private_cache_control(self):

        response = self.client.get('/accounts/')

        self.assertIn(
            'no-store',
            response['Cache-Control']
        )
