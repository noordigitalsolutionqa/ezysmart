import os

from django.core.exceptions import ImproperlyConfigured

from .database_production import production_database
from .performance import configure_performance
from .security import (
    ALLOWED_HOSTS, AXES_COOLOFF_TIME, AXES_ENABLE_ACCESS_FAILURE_LOG,
    AXES_FAILURE_LIMIT, AXES_LOCKOUT_PARAMETERS, AXES_RESET_ON_SUCCESS,
    BASE_DIR, CSRF_COOKIE_SAMESITE, CSRF_COOKIE_SECURE,
    CSRF_TRUSTED_ORIGINS, DATA_UPLOAD_MAX_MEMORY_SIZE,
    DATA_UPLOAD_MAX_NUMBER_FIELDS, DATA_UPLOAD_MAX_NUMBER_FILES, DEBUG,
    FILE_UPLOAD_MAX_MEMORY_SIZE, PASSWORD_HASHERS, SECRET_KEY,
    SECURE_CONTENT_TYPE_NOSNIFF, SECURE_CROSS_ORIGIN_OPENER_POLICY,
    SECURE_HSTS_SECONDS, SECURE_REFERRER_POLICY, SECURE_SSL_REDIRECT,
    SESSION_COOKIE_AGE, SESSION_COOKIE_HTTPONLY, SESSION_COOKIE_SAMESITE,
    SESSION_COOKIE_SECURE, SESSION_SAVE_EVERY_REQUEST, X_FRAME_OPTIONS,
    env_bool,
)

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth',
    'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles',
    'axes', 'django_filters', 'rest_framework',
    'accounting', 'accounts', 'assistant', 'cart', 'core',
    'dashboard', 'discovery', 'hardening', 'inventory',
    'loyalty', 'marketing', 'notifications', 'orders',
    'payments', 'procurement', 'products', 'pwa', 'reviews',
    'seo', 'shipping', 'support', 'wishlist',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'hardening.middleware.SecurityHeadersMiddleware',
    'discovery.middleware.RecentlyViewedMiddleware',
    'seo.middleware.TrafficMiddleware',
    'axes.middleware.AxesMiddleware',
    'core.aqsa.PreviewNoCheckoutMiddleware',
]

if DEBUG:
    INSTALLED_APPS.append('django_browser_reload')
    MIDDLEWARE.extend([
        'core.development.DevelopmentNoCacheMiddleware',
        'core.browser_reload.SafeBrowserReloadMiddleware',
    ])

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.request',
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
            'assistant.context_processors.assistant_status',
            'cart.context_processors.cart_summary',
            'core.aqsa.navigation',
            'core.development.development_context',
            'marketing.context_processors.promotions',
            'marketing.context_processors.coupon_summary',
            'seo.context_processors.analytics_preferences',
        ],
    },
}]

# Isolated, EPHEMERAL preview only. A commercial AQSA launch must use
# PostgreSQL with its own persistent database; never reuse the EZY DB.
AQSA_DEMO_MODE = env_bool('AQSA_DEMO_MODE', False)
AQSA_PREVIEW_SQLITE = env_bool('AQSA_PREVIEW_SQLITE', False)
if AQSA_PREVIEW_SQLITE and not AQSA_DEMO_MODE:
    raise ImproperlyConfigured('AQSA_PREVIEW_SQLITE requires AQSA_DEMO_MODE=yes.')
if DEBUG or AQSA_PREVIEW_SQLITE:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / ('aqsa-preview.sqlite3' if AQSA_PREVIEW_SQLITE else 'db.sqlite3'),
        },
    }
else:
    DATABASES = production_database()

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': f'django.contrib.auth.password_validation.{validator}'}
    for validator in (
        'UserAttributeSimilarityValidator', 'MinimumLengthValidator',
        'CommonPasswordValidator', 'NumericPasswordValidator',
    )
]
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'accounts:dashboard'
LOGOUT_REDIRECT_URL = 'home'
LANGUAGE_CODE = 'en-in'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

SITE_URL = os.getenv('DJANGO_SITE_URL') or os.getenv(
    'RENDER_EXTERNAL_URL', 'http://localhost:8000' if DEBUG else ''
)
if not SITE_URL:
    raise ImproperlyConfigured('DJANGO_SITE_URL is required in production.')
SEO_INDEXING_ENABLED = env_bool('DJANGO_SEO_INDEXING_ENABLED')

EMAIL_BACKEND = os.getenv(
    'DJANGO_EMAIL_BACKEND',
    'django.core.mail.backends.console.EmailBackend' if DEBUG
    else 'django.core.mail.backends.dummy.EmailBackend',
)
DEFAULT_FROM_EMAIL = os.getenv('DJANGO_DEFAULT_FROM_EMAIL', 'hello@aqsa.example')
configure_performance(globals())
