from django import template

register = template.Library()


STAGES = [

    ("pending", "Order Placed",
     "Your order has been received."),

    ("confirmed", "Confirmed",
     "Your order has been confirmed."),

    ("processing", "Processing",
     "Your products are being prepared."),

    ("packed", "Packed",
     "Your order has been packed."),

    ("shipped", "Shipped",
     "Your order has been dispatched."),

    ("out_for_delivery", "Out for Delivery",
     "Your order is on its final delivery journey."),

    ("delivered", "Delivered",
     "Your order has been delivered."),

]


@register.inclusion_tag(
    "components/premium_tracking.html"
)
def premium_tracking(order):

    if order is None:
        return {}

    status = order.status

    terminal = status in {
        "cancelled",
        "returned"
    }

    stage_codes = [
        stage[0]
        for stage in STAGES
    ]

    current = (
        stage_codes.index(status)
        if status in stage_codes
        else -1
    )

    timeline = []

    if not terminal and current >= 0:

        for index, stage in enumerate(STAGES):

            if index < current:

                state = "completed"

            elif index == current:

                state = "current"

            else:

                state = "upcoming"

            timeline.append({

                "code": stage[0],

                "title": stage[1],

                "description": stage[2],

                "state": state,

            })

    return {

        "order": order,

        "timeline": timeline,

        "terminal": terminal,

        "unknown_status": (
            current < 0 and not terminal
        ),

    }

