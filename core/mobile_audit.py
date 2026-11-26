from django.conf import settings


def mobile_audit_context(request):

    return {

        "ezy_mobile_audit_enabled":
            bool(settings.DEBUG)

    }
