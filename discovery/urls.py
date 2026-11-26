from django.urls import path

from . import views

app_name = 'discovery'

urlpatterns = [

    path(
        '',
        views.search,
        name='search'
    ),

    path(
        'suggest/',
        views.autocomplete,
        name='autocomplete'
    ),

    path(
        'analytics/',
        views.analytics,
        name='analytics'
    ),

]
