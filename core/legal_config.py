import os


def business_information():

    return {

        "store_name": "Ezy Smart Shop",

        "legal_name": os.getenv(
            "EZY_LEGAL_NAME", ""
        ),

        "business_address": os.getenv(
            "EZY_BUSINESS_ADDRESS", ""
        ),

        "support_email": os.getenv(
            "EZY_SUPPORT_EMAIL", ""
        ),

        "support_phone": os.getenv(
            "EZY_SUPPORT_PHONE", ""
        ),

        "grievance_officer": os.getenv(
            "EZY_GRIEVANCE_OFFICER", ""
        ),

        "grievance_email": os.getenv(
            "EZY_GRIEVANCE_EMAIL", ""
        ),

        "grievance_phone": os.getenv(
            "EZY_GRIEVANCE_PHONE", ""
        ),

        "gstin": os.getenv(
            "EZY_GSTIN", ""
        ),

        "return_days": os.getenv(
            "EZY_RETURN_DAYS", ""
        ),

        "refund_days": os.getenv(
            "EZY_REFUND_DAYS", ""
        ),

        "dispatch_days": os.getenv(
            "EZY_DISPATCH_DAYS", ""
        ),

        "support_hours": os.getenv(
            "EZY_SUPPORT_HOURS", ""
        ),

        "effective_date": os.getenv(
            "EZY_POLICY_EFFECTIVE_DATE", ""
        ),

        "policies_approved": (
            os.getenv(
                "EZY_POLICIES_APPROVED", "no"
            ).lower() == "yes"
        )

    }


def missing_business_information():

    business = business_information()

    required = [

        "legal_name",
        "business_address",
        "support_email",
        "support_phone",
        "grievance_officer",
        "grievance_email",
        "grievance_phone",
        "return_days",
        "refund_days",
        "dispatch_days",
        "support_hours",
        "effective_date"

    ]

    return [

        field

        for field in required

        if not business[field].strip()

    ]

