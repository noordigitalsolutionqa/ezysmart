from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product


class CollectionDirectoryTests(TestCase):

    def test_directory_available(self):

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_active_collection_visible(self):

        category = Category.objects.create(
            name="Test Collection",
            slug="test-collection",
            is_active=True
        )

        Product.objects.create(
            name="Collection Product",
            slug="collection-product",
            sku="COLLECTION-TEST-001",
            category=category,
            price=299,
            stock=5,
            is_active=True
        )

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertContains(
            response,
            "Test Collection"
        )

    def test_empty_category_hidden(self):

        Category.objects.create(
            name="Empty Test Category",
            slug="empty-test-category",
            is_active=True
        )

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertNotContains(
            response,
            "Empty Test Category"
        )

