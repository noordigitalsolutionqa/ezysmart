from decimal import Decimal
from collections import Counter

from django.db.models import Count
from django.utils import timezone

from orders.models import Order
from payments.models import PaymentTransaction, Refund


ZERO = Decimal("0.00")


def reconcile_payments():

    issues = []

    totals = {

        "orders_reviewed": 0,

        "recorded_verified_upi": ZERO,

        "recorded_paid_cod": ZERO,

        "completed_refunds": ZERO,

        "pending_payment_references": 0

    }

    def issue(code, severity, order, description):

        issues.append({

            "code": code,

            "severity": severity,

            "order_number": (
                order.order_number if order else None
            ),

            "description": description

        })

    orders = Order.objects.prefetch_related(
        "transactions"
    )

    refunds = {}

    for refund in Refund.objects.all():

        refunds[refund.order_id] = refund

        if refund.status == "completed":

            totals["completed_refunds"] += refund.amount

    for order in orders.iterator(chunk_size=200):

        totals["orders_reviewed"] += 1

        transactions = list(
            order.transactions.all()
        )

        verified = [

            transaction

            for transaction in transactions

            if transaction.status == "verified"

        ]

        pending = [

            transaction

            for transaction in transactions

            if transaction.status == "pending"

        ]

        verified_amount = sum(

            (
                transaction.amount

                for transaction in verified
            ),

            ZERO

        )

        totals[
            "pending_payment_references"
        ] += len(pending)

        if order.payment_method == "upi":

            totals[
                "recorded_verified_upi"
            ] += verified_amount

            if len(verified) > 1:

                issue(

                    "multiple_verified_transactions",

                    "CRITICAL",

                    order,

                    "More than one verified transaction."

                )

            if verified_amount > order.total:

                issue(

                    "overpayment",

                    "CRITICAL",

                    order,

                    "Verified amount exceeds order total."

                )

            if (

                order.payment_status == "paid"

                and verified_amount < order.total

            ):

                issue(

                    "underpayment",

                    "CRITICAL",

                    order,

                    "Paid order has insufficient verified funds."

                )

            if (

                verified_amount > ZERO

                and order.payment_status not in (
                    "paid", "refunded"
                )

            ):

                issue(

                    "payment_status_mismatch",

                    "CRITICAL",

                    order,

                    "Verified payment exists but order status differs."

                )

        elif order.payment_method == "cod":

            if order.payment_status == "paid":

                totals[
                    "recorded_paid_cod"
                ] += order.total

                if order.status not in (
                    "delivered", "returned"
                ):

                    issue(

                        "cod_status_mismatch",

                        "WARNING",

                        order,

                        "COD recorded as paid before delivery."

                    )

            if verified:

                issue(

                    "unexpected_cod_transaction",

                    "WARNING",

                    order,

                    "COD order contains verified UPI-style transactions."

                )

        if (

            order.status == "cancelled"

            and order.payment_status == "paid"

        ):

            issue(

                "cancelled_paid_order",

                "CRITICAL",

                order,

                "Cancelled order still recorded as paid."

            )

        if (

            order.status == "cancelled"

            and pending

        ):

            issue(

                "cancelled_pending_reference",

                "CRITICAL",

                order,

                "Cancelled order has pending payment references."

            )

        if (

            order.payment_method == "upi"

            and order.payment_status == "unpaid"

            and order.status in (

                "confirmed",

                "processing",

                "packed",

                "shipped",

                "out_for_delivery",

                "delivered"

            )

        ):

            issue(

                "unpaid_order_fulfilment",

                "CRITICAL",

                order,

                "Unpaid UPI order has entered fulfilment."

            )

        if len(pending) > 1:

            issue(

                "multiple_pending_references",

                "WARNING",

                order,

                "Multiple payment references require review."

            )

        for transaction in pending:

            if transaction.amount != order.total:

                issue(

                    "pending_amount_mismatch",

                    "WARNING",

                    order,

                    "Pending payment amount differs from order total."

                )

        refund = refunds.get(order.pk)

        if refund:

            if refund.amount <= ZERO:

                issue(

                    "invalid_refund_amount",

                    "CRITICAL",

                    order,

                    "Refund amount is not positive."

                )

            if refund.amount > order.total:

                issue(

                    "excess_refund",

                    "CRITICAL",

                    order,

                    "Refund exceeds original order total."

                )

            if (

                refund.status == "completed"

                and order.payment_status != "refunded"

            ):

                issue(

                    "refund_status_mismatch",

                    "CRITICAL",

                    order,

                    "Completed refund does not match payment status."

                )

            if (

                refund.status == "completed"

                and refund.amount != order.total

            ):

                issue(

                    "partial_refund_review",

                    "WARNING",

                    order,

                    "Completed refund differs from full order total."

                )

        if (

            order.payment_status == "refunded"

            and (

                not refund

                or refund.status != "completed"

            )

        ):

            issue(

                "missing_completed_refund",

                "CRITICAL",

                order,

                "Refunded order has no completed refund record."

            )

        expected_total = (

            order.subtotal

            + order.shipping_charge

            - order.discount

        )

        if expected_total != order.total:

            issue(

                "order_total_mismatch",

                "CRITICAL",

                order,

                "Subtotal, shipping and discount do not match total."

            )

    duplicates = PaymentTransaction.objects.values(

        "reference"

    ).annotate(

        occurrences=Count("id")

    ).filter(

        occurrences__gt=1

    )

    for duplicate in duplicates:

        issue(

            "duplicate_payment_reference",

            "CRITICAL",

            None,

            "Duplicate transaction reference detected."

        )

    counts = Counter(

        item["severity"]

        for item in issues

    )

    recorded_net = (

        totals["recorded_verified_upi"]

        + totals["recorded_paid_cod"]

        - totals["completed_refunds"]

    )

    totals["recorded_net_payments"] = recorded_net

    return {

        "generated_at": timezone.now().isoformat(),

        "source": "Local database records only",

        "bank_reconciled": False,

        "totals": {

            key: str(value)

            if isinstance(value,Decimal)

            else value

            for key,value in totals.items()

        },

        "critical_issues": counts["CRITICAL"],

        "warnings": counts["WARNING"],

        "issues": issues

    }

