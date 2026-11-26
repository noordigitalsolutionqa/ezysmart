from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_safe

from core.legal_config import (
    business_information,
    missing_business_information
)

from core.legal_content import POLICIES


@require_safe
def legal_page(request, slug):

    policy = POLICIES.get(slug)

    if not policy:

        raise Http404("Policy not found")

    business = business_information()

    draft = (

        not business["policies_approved"]

        or bool(missing_business_information())

    )

    response = render(

        request,

        "legal/policy.html",

        {

            "policy": policy,

            "policy_slug": slug,

            "business": business,

            "policy_draft": draft

        }

    )

    if draft:

        response["X-Robots-Tag"] = "noindex"

    return response


@require_safe
def legal_directory(request):

    return render(

        request,

        "legal/directory.html",

        {

            "policies": POLICIES,

            "business": business_information()

        }

    )

