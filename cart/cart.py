from decimal import Decimal
from products.models import Product


class Cart:

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get('shopping_cart', {})

    def save(self):
        self.session['shopping_cart'] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1, variant=None, replace=False):

        # EZY_POSITIVE_QUANTITY_CHECK
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
            raise ValueError('Quantity must be a positive integer.')
        key = f'{product.pk}:{variant.pk if variant else 0}'

        if not product.is_active or not product.category.is_active:
            raise ValueError('Product unavailable.')

        if variant:
            if variant.product_id != product.pk or not variant.is_active:
                raise ValueError('Invalid product variant.')

        elif product.variants.exists():
            raise ValueError('Please select a product variant.')

        stock = variant.stock if variant else product.stock

        current = self.cart.get(key, {}).get('quantity', 0)

        new_quantity = quantity if replace else current + quantity

        if new_quantity < 1:
            raise ValueError('Invalid quantity.')

        if new_quantity > stock:
            raise ValueError(f'Only {stock} items available.')

        self.cart[key] = {
            'product_id': product.pk,
            'variant_id': variant.pk if variant else None,
            'quantity': new_quantity
        }

        self.save()

    def remove(self, key):
        self.cart.pop(key, None)
        self.save()

    def clear(self):
        self.cart = {}
        self.save()

    def __len__(self):
        return sum(
            item['quantity']
            for item in self.cart.values()
        )

    def __iter__(self):

        for key, item in list(self.cart.items()):

            product = Product.objects.filter(
                pk=item['product_id'],
                is_active=True,
                category__is_active=True
            ).first()

            if not product:
                self.remove(key)
                continue

            variant = None

            if item['variant_id']:
                variant = product.variants.filter(
                    pk=item['variant_id'],
                    is_active=True
                ).first()

                if not variant:
                    self.remove(key)
                    continue

            elif product.variants.exists():
                self.remove(key)
                continue

            price = variant.price if variant else product.price
            stock = variant.stock if variant else product.stock
            quantity = item['quantity']

            mrp = max(price, product.mrp or price) if not variant else price

            yield {
                'key': key,
                'product': product,
                'variant': variant,
                'quantity': quantity,
                'price': price,
                'stock': stock,
                'available': stock >= quantity,
                'total': price * quantity,
                'mrp_total': mrp * quantity,
                'savings': (mrp - price) * quantity
            }

    def total(self):
        return sum(
            (item['total'] for item in self),
            Decimal('0.00')
        )

    def savings(self):
        return sum(
            (item['savings'] for item in self),
            Decimal('0.00')
        )
