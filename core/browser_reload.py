from django.conf import settings
from django.urls import reverse, NoReverseMatch

from django_browser_reload.middleware import (
    BrowserReloadMiddleware
)


class SafeBrowserReloadMiddleware(
    BrowserReloadMiddleware
):

    def maybe_inject(self, request, response):

        if not settings.DEBUG:
            return

        try:

            reverse(
                "django_browser_reload:events"
            )

        except NoReverseMatch:

            # The development reload URL may be
            # unavailable during automated tests.
            return

        return super().maybe_inject(
            request,
            response
        )

