# EZY Smart Shop

EZY Smart Shop is a Django storefront with catalogue, checkout, COD and manual UPI payments, stock management, and order fulfilment.

## Run locally

Use Python 3.14 and run these commands from the checkout.

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Copy the generated value into `DJANGO_SECRET_KEY` in `.env` and wrap the value in single quotes. Keep `.env` outside Git. The example turns on Django's development settings, which use a local SQLite database.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open [the local store](http://127.0.0.1:8000/) or [Django admin](http://127.0.0.1:8000/admin/). A fresh database starts with an empty catalogue. The Git repository holds the application code and static assets. Product uploads and order and customer data live on the shop's own storage and database.

Run the test suite with `python manage.py test`.

## Production hosting

Use a host that runs Django and PostgreSQL and provides HTTPS. Install `requirements-production.txt` and set these values in the host environment.

| Variable | Value |
| --- | --- |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_SECRET_KEY` | A unique key generated for this deployment |
| `DJANGO_ALLOWED_HOSTS` | The public hostname, without the scheme |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | The public HTTPS origin |
| `DJANGO_SITE_URL` | The public HTTPS URL |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` | The PostgreSQL connection values |
| `DB_PORT` | Defaults to `5432` |
| `DB_SSLMODE` | Defaults to `verify-full`. Supply the database provider's CA if required. |

Run migrations and collect static assets during release.

```bash
python manage.py check --deploy
python manage.py migrate --noinput
python manage.py collectstatic --noinput
gunicorn config.wsgi:application
```

Set Gunicorn's bind address and trusted proxy settings according to the host. Configure persistent media storage and a mail backend before accepting live orders.
