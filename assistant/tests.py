import json

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import AssistantSettings
from .nlp import (
    normalize,
    extract_budget,
    detect_intent,
    extract_keywords
)


class AssistantTests(TestCase):

    def setUp(self):

        self.config = AssistantSettings.objects.create(
            is_enabled=True
        )

        self.url = reverse('assistant:chat')

    def chat(self, message):

        return self.client.post(
            self.url,
            data=json.dumps({'message':message}),
            content_type='application/json'
        )

    def test_normalization(self):

        self.assertEqual(
            normalize('  SHOW   KURTI '),
            'show kurti'
        )

    def test_budget_extraction(self):

        self.assertEqual(
            extract_budget('kurti under 500'),
            Decimal('500')
        )

    def test_rupee_budget(self):

        self.assertEqual(
            extract_budget('dress within ₹1000'),
            Decimal('1000')
        )

    def test_order_intent(self):

        self.assertEqual(
            detect_intent('track my order'),
            'order'
        )

    def test_payment_intent(self):

        self.assertEqual(
            detect_intent('cash on delivery'),
            'payment'
        )

    def test_malayalam_order_intent(self):

        self.assertEqual(
            detect_intent('ente order evide'),
            'order'
        )

    def test_keyword_extraction(self):

        self.assertEqual(
            extract_keywords('show me kurti under 500'),
            'kurti'
        )

    def test_greeting(self):

        result = self.chat('hello')

        self.assertEqual(result.status_code, 200)

        self.assertIn('message', result.json())

    def test_guest_order_privacy(self):

        result = self.chat('track my order')

        self.assertEqual(result.status_code, 200)

        self.assertIn(
            'sign in',
            result.json()['message'].lower()
        )

    def test_disabled_assistant(self):

        self.config.is_enabled = False
        self.config.save()

        self.assertEqual(
            self.chat('hello').status_code,
            503
        )

    def test_empty_message(self):

        self.assertEqual(
            self.chat('').status_code,
            400
        )

    def test_long_message(self):

        self.assertEqual(
            self.chat('a' * 501).status_code,
            400
        )

    def test_get_not_allowed(self):

        self.assertEqual(
            self.client.get(self.url).status_code,
            405
        )

    def test_invalid_message_type(self):

        self.assertEqual(
            self.chat(123).status_code,
            400
        )

    def test_rate_limit(self):

        for _ in range(15):

            self.assertEqual(
                self.chat('hello').status_code,
                200
            )

        self.assertEqual(
            self.chat('hello').status_code,
            429
        )
