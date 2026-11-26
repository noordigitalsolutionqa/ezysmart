import os

from pathlib import Path
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


def env_bool(name, default=False):

    return os.getenv(
        name,
        str(default)
    ).strip().lower() in (
        '1', 'true', 'yes', 'on'
    )


def env_list(name, default=''):

    return [
        value.strip()
        for value in os.getenv(
            name, default
        ).split(',')
        if value.strip()
    ]


SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')

if not SECRET_KEY:

    raise ImproperlyConfigured(
        'DJANGO_SECRET_KEY is missing.'
    )


DEBUG = env_bool('DJANGO_DEBUG')

ALLOWED_HOSTS = env_list(
    'DJANGO_ALLOWED_HOSTS',
    'localhost,127.0.0.1,[::1]'
)

CSRF_TRUSTED_ORIGINS = env_list(
    'DJANGO_CSRF_TRUSTED_ORIGINS'
)

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_SAMESITE = 'Lax'

SESSION_COOKIE_AGE = 60 * 60 * 24 * 7

SESSION_SAVE_EVERY_REQUEST = False

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'

X_FRAME_OPTIONS = 'DENY'

DATA_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024

FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024

DATA_UPLOAD_MAX_NUMBER_FIELDS = 2000

DATA_UPLOAD_MAX_NUMBER_FILES = 20

PASSWORD_HASHERS = [

    'django.contrib.auth.hashers.Argon2PasswordHasher',

    'django.contrib.auth.hashers.PBKDF2PasswordHasher',

    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',

    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',

    'django.contrib.auth.hashers.ScryptPasswordHasher',

]


AXES_FAILURE_LIMIT = 5

AXES_COOLOFF_TIME = 1

AXES_LOCKOUT_PARAMETERS = ['username', 'ip_address']

AXES_RESET_ON_SUCCESS = True

AXES_ENABLE_ACCESS_FAILURE_LOG = True


if DEBUG:

    SESSION_COOKIE_SECURE = False

    CSRF_COOKIE_SECURE = False

    SECURE_SSL_REDIRECT = False

    SECURE_HSTS_SECONDS = 0

else:

    if not os.getenv('DJANGO_ALLOWED_HOSTS'):

        raise ImproperlyConfigured(
            'Production ALLOWED_HOSTS must be configured.'
        )

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True

    SECURE_HSTS_SECONDS = 300

    SECURE_HSTS_INCLUDE_SUBDOMAINS = False

    SECURE_HSTS_PRELOAD = False
