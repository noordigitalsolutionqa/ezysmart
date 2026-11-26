from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import home

urlpatterns = [
    path('', include('core.legal_urls')),
    path('', include('seo.urls')),
    path('', include('pwa.urls')),
    path('assistant/', include('assistant.urls')),
    path('search/', include('discovery.urls')),
    path('notifications/', include('notifications.urls')),
    path('rewards/', include('loyalty.urls')),
    path('reviews/', include('reviews.urls')),
    path('marketing/', include('marketing.urls')),
    path('accounting/', include('accounting.urls')),
    path('inventory/', include('inventory.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('payments/', include('payments.urls')),
    path('orders/', include('orders.urls')),
    path('wishlist/', include('wishlist.urls')),
    path('cart/', include('cart.urls')),
    path('accounts/', include('accounts.urls')),
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('shop/', include('products.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )


from django.urls import path
from core.image_credits import image_credits

urlpatterns += [
    path(
        "image-credits/",
        image_credits,
        name="image_credits"
    ),
]



# EZY LIVE RELOAD URL

from django.conf import settings
from django.urls import include, path

if settings.DEBUG:

    urlpatterns += [
        path(
            "__reload__/",
            include("django_browser_reload.urls")
        ),
    ]



# EZY COLLECTION DIRECTORY

from django.urls import path
from core.collection_directory import collection_directory

urlpatterns += [

    path(
        "collections/",
        collection_directory,
        name="collection_directory"
    )

]

