#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/mobile-audit-fix-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r config core scripts "$BACKUP/"

echo "Backup saved: $BACKUP"

# ========================================
# SAFE BROWSER RELOAD MIDDLEWARE
# ========================================

cat > core/browser_reload.py <<'PY'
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

PY

# ========================================
# ACTIVATE SAFE MIDDLEWARE
# ========================================

python - <<'PY'
from pathlib import Path

path = Path("config/settings.py")

source = path.read_text()

marker = "# EZY SAFE BROWSER RELOAD"

if marker not in source:

    source += """

# EZY SAFE BROWSER RELOAD

MIDDLEWARE = [

    "core.browser_reload.SafeBrowserReloadMiddleware"

    if middleware ==
    "django_browser_reload.middleware.BrowserReloadMiddleware"

    else middleware

    for middleware in MIDDLEWARE

]

"""

    compile(
        source,
        str(path),
        "exec"
    )

    path.write_text(source)

    print(
        "PASS: Safe browser reload configuration installed."
    )

else:

    print(
        "Safe browser reload already configured."
    )

PY

# ========================================
# REGRESSION TESTS
# ========================================

cat > core/test_browser_reload.py <<'PY'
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

PY

rollback() {

    echo ""
    echo "Compatibility verification failed."

    cp "$BACKUP/config/settings.py" \
       config/settings.py

    if [ -f "$BACKUP/core/browser_reload.py" ]; then

        cp "$BACKUP/core/browser_reload.py" \
           core/browser_reload.py

    else

        rm -f core/browser_reload.py

    fi

    if [ -f "$BACKUP/core/test_browser_reload.py" ]; then

        cp "$BACKUP/core/test_browser_reload.py" \
           core/test_browser_reload.py

    else

        rm -f core/test_browser_reload.py

    fi

    echo "Previous configuration restored."

}

echo ""
echo "Verifying middleware compatibility..."

if ! python manage.py check; then
    rollback
    exit 1
fi

if ! python manage.py test core.test_browser_reload; then
    rollback
    exit 1
fi

echo ""
echo "Running complete project tests..."

if ! python manage.py test; then
    rollback
    exit 1
fi

echo ""
echo "Browser reload compatibility verified."

# ========================================
# REINSTALL MOBILE AUDIT
# ========================================

if [ ! -f scripts/install_mobile_audit.sh ]; then

    echo "Mobile audit installer not found."
    exit 1

fi

echo ""
echo "Reinstalling mobile UI audit..."

bash scripts/install_mobile_audit.sh

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " MOBILE AUDIT REPAIR COMPLETE"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo "All verification commands passed."
echo "No additional server started."
echo ""
echo "Add ?ui_audit=1 to your development page."

