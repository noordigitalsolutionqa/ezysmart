from django.test import TestCase, override_settings
from django.urls import reverse

from products.models import Category, Product
from seo.models import SEOSettings
from seo.services import (
    absolute_url,
    clean_description,
    product_metadata
)
from seo.structured_data import product_schema


@override_settings(
    SITE_URL='https://example.com',
    SEO_INDEXING_ENABLED=True
)
class SEOTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Premium Kurti',
            slug='premium-kurti',
            sku='SEO-001',
            description='Elegant fashion product',
            price=699,
            stock=10
        )

    def test_absolute_url(self):
        self.assertEqual(
            absolute_url('/shop/'),
            'https://example.com/shop/'
        )

    def test_description_cleanup(self):
        self.assertEqual(
            clean_description('<b>Premium</b> Kurti'),
            'Premium Kurti'
        )

    def test_description_length(self):
        self.assertEqual(
            len(clean_description('a' * 300)),
            160
        )

    def test_product_metadata(self):
        self.assertIn(
            'Premium Kurti',
            product_metadata(self.product)['title']
        )

    def test_product_schema_type(self):
        self.assertEqual(
            product_schema(self.product)['@type'],
            'Product'
        )

    def test_product_currency(self):
        self.assertEqual(
            product_schema(self.product)['offers']['priceCurrency'],
            'INR'
        )

    def test_product_stock(self):
        self.assertTrue(
            product_schema(self.product)['offers']['availability']
            .endswith('InStock')
        )

    def test_no_fake_ratings(self):
        self.assertNotIn(
            'aggregateRating',
            product_schema(self.product)
        )

    def test_sitemap(self):
        result = self.client.get(reverse('seo:sitemap'))
        self.assertEqual(result.status_code, 200)
        self.assertContains(result, 'premium-kurti')

    def test_inactive_product_excluded(self):
        self.product.is_active = False
        self.product.save()

        result = self.client.get(reverse('seo:sitemap'))
        self.assertNotContains(result, 'premium-kurti')

    def test_robots(self):
        result = self.client.get(reverse('seo:robots'))
        self.assertContains(result, 'Sitemap:')

    @override_settings(SEO_INDEXING_ENABLED=False)
    def test_development_robots(self):
        result = self.client.get(reverse('seo:robots'))
        self.assertContains(result, 'Disallow: /')

    def test_analytics_requires_staff(self):
        result = self.client.get(reverse('seo:analytics'))
        self.assertEqual(result.status_code, 302)

    def test_analytics_disabled_by_default(self):
        config = SEOSettings.objects.create()
        self.assertFalse(config.analytics_enabled)

    def test_consent_accept(self):
        self.client.post(
            reverse('seo:consent'),
            {'choice': 'accept'}
        )
        self.assertTrue(
            self.client.session['traffic_consent']
        )

    def test_consent_decline(self):
        self.client.post(
            reverse('seo:consent'),
            {'choice': 'decline'}
        )
        self.assertFalse(
            self.client.session['traffic_consent']
        )
