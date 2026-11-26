from django.test import TestCase

from products.models import Product

from products.catalogue_import import (

    validate_row,

    apply_catalogue,

    preview_catalogue,

    generate_sku

)


class CatalogueImportTests(TestCase):

    def row(self, **kwargs):

        data = {

            "sku": "CATALOGUE-TEST-001",

            "name": "Catalogue Test Kurti",

            "category": "Test Kurtis",

            "brand": "",

            "short_description": "Test",

            "description": "Test description",

            "price": "499.00",

            "mrp": "699.00",

            "cost_price": "250.00",

            "stock": "0",

            "is_active": "0",

            "is_featured": "0",

            "is_new_arrival": "0"

        }

        data.update(kwargs)

        return {

            "line": 2,

            "data": validate_row(data)

        }

    def test_valid_product_import(self):

        result = apply_catalogue(
            [self.row()]
        )

        self.assertEqual(
            result["created"],1
        )

        self.assertTrue(

            Product.objects.filter(

                sku="CATALOGUE-TEST-001"

            ).exists()

        )

    def test_invalid_price(self):

        with self.assertRaises(ValueError):

            self.row(price="-50")

    def test_invalid_mrp(self):

        with self.assertRaises(ValueError):

            self.row(mrp="100")

    def test_invalid_stock(self):

        with self.assertRaises(ValueError):

            self.row(stock="-1")

    def test_automatic_sku(self):

        sku = generate_sku()

        self.assertTrue(
            sku.startswith("EZY-")
        )

    def test_preview_no_database_changes(self):

        preview_catalogue(
            [self.row()]
        )

        self.assertFalse(

            Product.objects.filter(

                sku="CATALOGUE-TEST-001"

            ).exists()

        )

    def test_active_product_without_image_blocked(self):

        result = preview_catalogue(

            [self.row(is_active="1")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_initial_stock_requires_adjustment(self):

        result = preview_catalogue(

            [self.row(stock="10")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_existing_product_update(self):

        apply_catalogue(
            [self.row()]
        )

        result = apply_catalogue(

            [self.row(price="549.00")]

        )

        self.assertEqual(
            result["updated"],1
        )

    def test_existing_stock_change_blocked(self):

        apply_catalogue(
            [self.row()]
        )

        result = preview_catalogue(

            [self.row(stock="20")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_new_product_inactive(self):

        apply_catalogue(
            [self.row()]
        )

        product = Product.objects.get(

            sku="CATALOGUE-TEST-001"

        )

        self.assertFalse(
            product.is_active
        )

