import json

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse


class PWATests(SimpleTestCase):

    def test_manifest_available(self):

        response = self.client.get(
            reverse('pwa:manifest')
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_manifest_content_type(self):

        response = self.client.get(
            reverse('pwa:manifest')
        )

        self.assertEqual(
            response['Content-Type'],
            'application/manifest+json'
        )

    def test_manifest_application_name(self):

        response = self.client.get(
            reverse('pwa:manifest')
        )

        content = b''.join(
            response.streaming_content
        )

        manifest = json.loads(content)

        self.assertEqual(
            manifest['name'],
            'EZY Smart Shop'
        )

    def test_manifest_standalone(self):

        path = (
            Path(settings.BASE_DIR)
            / 'static/pwa/manifest.json'
        )

        manifest = json.loads(path.read_text())

        self.assertEqual(
            manifest['display'],
            'standalone'
        )

    def test_service_worker_available(self):

        response = self.client.get(
            reverse('pwa:service_worker')
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_service_worker_scope(self):

        response = self.client.get(
            reverse('pwa:service_worker')
        )

        self.assertEqual(
            response['Service-Worker-Allowed'],
            '/'
        )

    def test_service_worker_cache_control(self):

        response = self.client.get(
            reverse('pwa:service_worker')
        )

        self.assertEqual(
            response['Cache-Control'],
            'no-cache'
        )

    def test_required_icons(self):

        directory = (
            Path(settings.BASE_DIR)
            / 'static/pwa/icons'
        )

        for name in [
            'icon-192.png',
            'icon-512.png',
            'maskable-512.png',
            'icon-180.png'
        ]:

            self.assertTrue(
                (directory / name).exists()
            )

    def test_offline_page_exists(self):

        path = (
            Path(settings.BASE_DIR)
            / 'static/pwa/offline.html'
        )

        self.assertTrue(path.exists())

    def test_service_worker_post_not_allowed(self):

        response = self.client.post(
            reverse('pwa:service_worker')
        )

        self.assertEqual(
            response.status_code,
            405
        )
