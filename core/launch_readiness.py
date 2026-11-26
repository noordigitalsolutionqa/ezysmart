from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.db.models import Q, F

from products.models import Product
from shipping.models import ShippingZone
from orders.models import Order
from payments.models import PaymentTransaction


def evaluate_launch_readiness():

    checks = []

    def add(name, count, severity, description):

        checks.append({

            "name": name,

            "count": count,

            "status": severity if count else "PASS",

            "description": description

        })

    products = Product.objects.filter(

        is_active=True,

        category__is_active=True

    )

    add(

        "empty_catalogue",

        int(not products.exists()),

        "BLOCKER",

        "At least one active product is required."

    )

    add(

        "demo_products",

        products.filter(
            sku__startswith="EZY-DEMO-"
        ).count(),

        "BLOCKER",

        "Active demonstration products must be reviewed."

    )

    add(

        "missing_product_images",

        products.filter(
            Q(image="") | Q(image__isnull=True)
        ).count(),

        "BLOCKER",

        "Active products require genuine photographs."

    )

    missing_files = 0
    invalid_variants = 0
    unavailable_products = 0

    for product in products.prefetch_related(
        "variants"
    ):

        if product.image:

            try:

                exists = product.image.storage.exists(
                    product.image.name
                )

            except Exception:

                exists = False

            if not exists:

                missing_files += 1

        variants = list(
            product.variants.all()
        )

        if variants:

            available = any(

                variant.is_active
                and variant.stock > 0

                for variant in variants

            )

            invalid_variants += sum(

                variant.is_active
                and (
                    variant.price <= 0
                    or variant.stock < 0
                )

                for variant in variants

            )

        else:

            available = product.stock > 0

        if not available:

            unavailable_products += 1

    add(

        "missing_image_files",

        missing_files,

        "BLOCKER",

        "Product image references must exist."

    )

    add(

        "invalid_product_prices",

        products.filter(
            price__lte=0
        ).count(),

        "BLOCKER",

        "Active product prices must be positive."

    )

    add(

        "invalid_mrp",

        products.filter(

            mrp__isnull=False,

            mrp__lt=F("price")

        ).count(),

        "BLOCKER",

        "MRP cannot be lower than selling price."

    )

    add(

        "invalid_product_stock",

        products.filter(
            stock__lt=0
        ).count(),

        "BLOCKER",

        "Negative product stock requires investigation."

    )

    add(

        "invalid_variants",

        invalid_variants,

        "BLOCKER",

        "Active variants require valid price and stock."

    )

    add(

        "unavailable_products",

        unavailable_products,

        "WARNING",

        "Some active products are out of stock."

    )

    add(

        "shipping_zones",

        int(

            not ShippingZone.objects.filter(
                is_active=True
            ).exists()

        ),

        "BLOCKER",

        "At least one active shipping zone is required."

    )

    add(

        "pending_payment_references",

        PaymentTransaction.objects.filter(
            status="pending"
        ).count(),

        "WARNING",

        "Pending payment references require verification."

    )

    stale_orders = Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lt=(
            timezone.now() - timedelta(hours=24)
        )

    )

    add(

        "ageing_unpaid_orders",

        stale_orders.count(),

        "WARNING",

        "Unpaid UPI orders older than 24 hours require review."

    )

    add(

        "development_mode",

        int(settings.DEBUG),

        "BLOCKER",

        "DEBUG must be disabled in production."

    )

    add(

        "production_database",

        int(

            "postgresql" not in

            settings.DATABASES["default"]["ENGINE"]

        ),

        "BLOCKER",

        "Production deployment requires PostgreSQL."

    )

    add(

        "secure_session_cookie",

        int(not settings.SESSION_COOKIE_SECURE),

        "BLOCKER",

        "Secure session cookies are required."

    )

    add(

        "secure_csrf_cookie",

        int(not settings.CSRF_COOKIE_SECURE),

        "BLOCKER",

        "Secure CSRF cookies are required."

    )

    add(

        "https_redirect",

        int(not settings.SECURE_SSL_REDIRECT),

        "BLOCKER",

        "HTTPS redirection must be configured."

    )

    blockers = [

        check for check in checks

        if check["status"] == "BLOCKER"

    ]

    warnings = [

        check for check in checks

        if check["status"] == "WARNING"

    ]

    return {

        "generated_at": timezone.now().isoformat(),

        "active_products": products.count(),

        "checks": checks,

        "blockers": len(blockers),

        "warnings": len(warnings),

        "automated_checks_passed": not blockers

    }

