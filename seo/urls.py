from django.urls import path
from . import views

app_name = 'seo'

urlpatterns = [

    path(
        'robots.txt',
        views.robots,
        name='robots'
    ),

    path(
        'sitemap.xml',
        views.sitemap,
        name='sitemap'
    ),

    path(
        'traffic-analytics/',
        views.analytics,
        name='analytics'
    ),

]


from .consent import analytics_consent

urlpatterns += [
    path(
        'analytics-consent/',
        analytics_consent,
        name='consent'
    )
]

