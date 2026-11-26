import os

from django.core.exceptions import ImproperlyConfigured


def production_database():

    required = [
        'DB_NAME',
        'DB_USER',
        'DB_PASSWORD',
        'DB_HOST'
    ]

    missing = [
        key for key in required
        if not os.getenv(key)
    ]

    if missing:

        raise ImproperlyConfigured(
            'Missing database configuration: '
            + ', '.join(missing)
        )

    return {

        'default': {

            'ENGINE':
                'django.db.backends.postgresql',

            'NAME':
                os.environ['DB_NAME'],

            'USER':
                os.environ['DB_USER'],

            'PASSWORD':
                os.environ['DB_PASSWORD'],

            'HOST':
                os.environ['DB_HOST'],

            'PORT':
                os.getenv('DB_PORT', '5432'),

            'CONN_MAX_AGE': 60,

            'CONN_HEALTH_CHECKS': True,

            'OPTIONS': {

                'sslmode':
                    os.getenv(
                        'DB_SSLMODE',
                        'verify-full'
                    )

            }

        }

    }
