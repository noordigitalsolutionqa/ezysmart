from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):

    help = 'EZY Smart Shop security readiness report'

    def handle(self, *args, **options):

        checks = [

            (
                'Secret key configured',
                bool(settings.SECRET_KEY)
            ),

            (
                'Session HTTPOnly',
                settings.SESSION_COOKIE_HTTPONLY
            ),

            (
                'CSRF middleware',
                'django.middleware.csrf.CsrfViewMiddleware'
                in settings.MIDDLEWARE
            ),

            (
                'Clickjacking protection',
                settings.X_FRAME_OPTIONS == 'DENY'
            ),

            (
                'Login rate limiting',
                'axes' in settings.INSTALLED_APPS
            ),

            (
                'Argon2 password hashing',
                'Argon2PasswordHasher'
                in settings.PASSWORD_HASHERS[0]
            ),

            (
                'Security headers middleware',
                'hardening.middleware.SecurityHeadersMiddleware'
                in settings.MIDDLEWARE
            ),

            (
                'Private environment file',
                Path('.env').exists()
                and Path('.env').stat().st_mode & 0o077 == 0
            ),

            (
                'Production DEBUG disabled',
                not settings.DEBUG
            ),

            (
                'HTTPS redirection',
                settings.SECURE_SSL_REDIRECT
            ),

            (
                'Secure session cookies',
                settings.SESSION_COOKIE_SECURE
            ),

            (
                'Secure CSRF cookies',
                settings.CSRF_COOKIE_SECURE
            ),

            (
                'Production PostgreSQL',
                connection.vendor == 'postgresql'
            )

        ]

        self.stdout.write(
            '\nEZY SMART SHOP SECURITY AUDIT\n'
        )

        passed = 0

        for name, result in checks:

            if result:

                passed += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f'PASS: {name}'
                    )
                )

            else:

                self.stdout.write(
                    self.style.WARNING(
                        f'REVIEW: {name}'
                    )
                )

        self.stdout.write(
            f'\nConfigured checks: {passed}/{len(checks)}'
        )

        self.stdout.write(
            'This report is not a penetration test.'
        )
