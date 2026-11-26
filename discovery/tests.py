from django.test import TestCase
from django.urls import reverse

from products.models import (
    Product,
    Category,
    ProductVariant
)

from .services import (
    search_products,
    apply_filters,
    normalize_query,
    parse_price
)


class DiscoveryTests(TestCase):

    def setUp(self):

        self.category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Premium Floral Kurti',
            slug='premium-floral-kurti',
            sku='SEARCH-001',
            description='Elegant cotton fashion',
            price=699,
            stock=10
        )

    def test_product_name_search(self):

        self.assertIn(
            self.product,
            search_products('Kurti')
        )

    def test_sku_search(self):

        self.assertIn(
            self.product,
            search_products('SEARCH-001')
        )

    def test_category_search(self):

        self.assertIn(
            self.product,
            search_products('Fashion')
        )

    def test_description_search(self):

        self.assertIn(
            self.product,
            search_products('cotton')
        )

    def test_typo_tolerance(self):

        self.assertIn(
            self.product,
            search_products('Kurtii')
        )

    def test_inactive_product_hidden(self):

        self.product.is_active = False
        self.product.save()

        self.assertFalse(
            search_products('Kurti').exists()
        )

    def test_inactive_category_hidden(self):

        self.category.is_active = False
        self.category.save()

        self.assertFalse(
            search_products('Kurti').exists()
        )

    def test_minimum_price(self):

        result = apply_filters(
            search_products('Kurti'),
            {'min_price': '1000'}
        )

        self.assertFalse(result.exists())

    def test_stock_filter(self):

        self.product.stock = 0
        self.product.save()

        result = apply_filters(
            search_products('Kurti'),
            {'stock': '1'}
        )

        self.assertFalse(result.exists())

    def test_variant_filter(self):

        ProductVariant.objects.create(
            product=self.product,
            sku='SEARCH-V1',
            size='M',
            color='Pink',
            price=799,
            stock=5
        )

        result = apply_filters(
            search_products('Kurti'),
            {
                'colour': 'Pink',
                'size': 'M',
                'stock': '1'
            }
        )

        self.assertIn(self.product, result)

    def test_autocomplete(self):

        response = self.client.get(
            reverse('discovery:autocomplete'),
            {'q': 'Kurti'}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()['results'][0]['name'],
            self.product.name
        )

    def test_search_page(self):

        response = self.client.get(
            reverse('discovery:search'),
            {'q': 'Kurti'}
        )

        self.assertEqual(response.status_code, 200)

    def test_invalid_price(self):

        self.assertIsNone(parse_price('NaN'))

        self.assertIsNone(parse_price('-100'))

    def test_query_length_limit(self):

        self.assertEqual(
            len(normalize_query('a' * 200)),
            150
        )

    def test_analytics_requires_staff(self):

        response = self.client.get(
            reverse('discovery:analytics')
        )

        self.assertEqual(response.status_code, 302)
