from unittest.mock import patch

from django.http import HttpResponse
from django.test import (
    SimpleTestCase,
    RequestFactory,
    override_settings
)
from django.urls import NoReverseMatch

from core.browser_reload import (
    SafeBrowserReloadMiddleware
)


class BrowserReloadCompatibilityTests(
    SimpleTestCase
):

    def setUp(self):

        self.request = RequestFactory().get("/")

        self.response = HttpResponse(
            "<html><body>Test</body></html>"
        )

        with override_settings(DEBUG=True):

            self.middleware = (
                SafeBrowserReloadMiddleware(
                    lambda request: self.response
                )
            )

    @override_settings(DEBUG=True)
    @patch(
        "core.browser_reload.reverse",
        side_effect=NoReverseMatch
    )
    def test_missing_reload_namespace(
        self,
        mocked_reverse
    ):

        self.middleware.maybe_inject(
            self.request,
            self.response
        )

        self.assertEqual(
            self.response.status_code,
            200
        )

        mocked_reverse.assert_called_once()

    @override_settings(DEBUG=False)
    @patch("core.browser_reload.reverse")
    def test_production_reload_disabled(
        self,
        mocked_reverse
    ):

        self.middleware.maybe_inject(
            self.request,
            self.response
        )

        mocked_reverse.assert_not_called()

    @override_settings(DEBUG=True)
    @patch(
        "core.browser_reload.reverse",
        return_value="/__reload__/events/"
    )
    @patch(
        "django_browser_reload.middleware."
        "BrowserReloadMiddleware.maybe_inject"
    )
    def test_normal_reload_preserved(
        self,
        mocked_inject,
        mocked_reverse
    ):

        self.middleware.maybe_inject(
            self.request,
            self.response
        )

        mocked_inject.assert_called_once_with(
            self.request,
            self.response
        )

