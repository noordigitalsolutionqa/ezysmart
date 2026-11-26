#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/dashboard-fix-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"

cp -r accounts "$BACKUP/"

echo "Backup saved: $BACKUP"

python - <<'PY'
from pathlib import Path
import ast

path = Path("accounts/premium.py")

if not path.exists():
    raise SystemExit(
        "Premium dashboard file not found."
    )

source = path.read_text()

tree = ast.parse(source)

view = next(
    (
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "premium_account"
    ),
    None
)

if view is None:
    raise SystemExit(
        "Premium dashboard function not found."
    )

function_source = ast.get_source_segment(
    source,
    view
)

if "Profile.objects.get_or_create" in function_source:

    print("Profile creation already exists.")

else:

    lines = source.splitlines(keepends=True)

    assignment = next(
        (
            node for node in view.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name)
                and target.id == "user"
                for target in node.targets
            )
        ),
        None
    )

    if assignment is None:
        raise SystemExit(
            "Dashboard user assignment not found."
        )

    indent = " " * assignment.col_offset

    lines.insert(
        assignment.end_lineno,
        "\n"
        + indent
        + "from accounts.models import Profile\n"
        + indent
        + "Profile.objects.get_or_create(user=user)\n"
    )

    updated = "".join(lines)

    compile(
        updated,
        str(path),
        "exec"
    )

    path.write_text(updated)

    print("PASS: Automatic customer profile creation restored.")

PY

rollback() {

    echo ""
    echo "Dashboard verification failed."

    cp "$BACKUP/accounts/premium.py" \
       accounts/premium.py

    echo "Previous dashboard file restored."

}

echo ""
echo "Checking Django configuration..."

if ! python manage.py check; then
    rollback
    exit 1
fi

echo ""
echo "Testing the previously failed dashboard test..."

if ! python manage.py test \
    accounts.tests.AccountTests.test_customer_dashboard
then
    rollback
    exit 1
fi

echo ""
echo "Testing all account functionality..."

if ! python manage.py test accounts; then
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
echo "========================================"
echo " CUSTOMER DASHBOARD FIX VERIFIED"
echo "========================================"

echo ""
echo "Reinstalling premium order tracking..."

if [ ! -f scripts/install_premium_tracking.sh ]; then

    echo "Tracking installer not found."
    exit 1

fi

bash scripts/install_premium_tracking.sh

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " DASHBOARD AND TRACKING REPAIR COMPLETE"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo "All verification commands passed."
echo "No additional server started."
echo ""

