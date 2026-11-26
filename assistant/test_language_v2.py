from django.test import SimpleTestCase

from assistant.language import (
    normalize_shopping_language
)


class AssistantLanguageTests(SimpleTestCase):

    def test_english(self):

        self.assertEqual(
            normalize_shopping_language(
                "Show Kurtis"
            ),
            "show kurtis"
        )

    def test_malayalam(self):

        self.assertEqual(
            normalize_shopping_language(
                "സാരി വേണം"
            ),
            "saree want"
        )

    def test_manglish(self):

        self.assertEqual(
            normalize_shopping_language(
                "kurti venam"
            ),
            "show kurtis"
        )

    def test_budget(self):

        self.assertEqual(
            normalize_shopping_language(
                "500 thazhe"
            ),
            "under 500"
        )

    def test_malayalam_digits(self):

        self.assertEqual(
            normalize_shopping_language(
                "൫൦൦ താഴെ"
            ),
            "under 500"
        )

    def test_order_status(self):

        self.assertEqual(
            normalize_shopping_language(
                "order evide"
            ),
            "order status"
        )

    def test_invalid_input(self):

        self.assertEqual(
            normalize_shopping_language(None),
            ""
        )

    def test_whitespace(self):

        self.assertEqual(
            normalize_shopping_language(
                "  Show    handbags  "
            ),
            "show handbags"
        )

