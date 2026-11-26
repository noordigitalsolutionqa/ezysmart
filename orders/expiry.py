from datetime import timedelta

from django.utils import timezone
from django.db.models import Exists, OuterRef

from orders.models import Order
from payments.models import PaymentTransaction


DEFAULT_EXPIRY_MINUTES = 30


def expiry_candidates(minutes=DEFAULT_EXPIRY_MINUTES):

    minutes = int(minutes)

    if minutes < 30:

        raise ValueError(
            "Reservation expiry must be at least 30 minutes."
        )

    cutoff = timezone.now() - timedelta(
        minutes=minutes
    )

    references = PaymentTransaction.objects.filter(

        order_id=OuterRef("pk")

    )

    return Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lte=cutoff

    ).annotate(

        has_payment_reference=Exists(references)

    ).filter(

        has_payment_reference=False

    ).order_by("created_at")


def protected_orders(minutes=DEFAULT_EXPIRY_MINUTES):

    cutoff = timezone.now() - timedelta(
        minutes=max(30,int(minutes))
    )

    references = PaymentTransaction.objects.filter(

        order_id=OuterRef("pk")

    )

    return Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lte=cutoff

    ).annotate(

        has_payment_reference=Exists(references)

    ).filter(

        has_payment_reference=True

    )


def expiry_report(minutes=DEFAULT_EXPIRY_MINUTES):

    candidates = expiry_candidates(minutes)

    rows = []

    for order in candidates.prefetch_related("items"):

        age = (

            timezone.now() - order.created_at

        ).total_seconds() / 60

        items = [

            {

                "product_id": item.product_id,

                "variant_id": item.variant_id,

                "sku": item.sku,

                "quantity": item.quantity

            }

            for item in order.items.all()

        ]

        rows.append({

            "order_number": order.order_number,

            "age_minutes": round(age,1),

            "total": str(order.total),

            "reserved_units": sum(

                item["quantity"]

                for item in items

            ),

            "items": items,

            "payment_status": order.payment_status,

            "review_required": True

        })

    return {

        "generated_at": timezone.now().isoformat(),

        "expiry_minutes": minutes,

        "candidate_orders": len(rows),

        "protected_orders":
            protected_orders(minutes).count(),

        "potential_recoverable_units": sum(

            row["reserved_units"]

            for row in rows

        ),

        "orders": rows,

        "automatic_cancellation_enabled": False

    }

