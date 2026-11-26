from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path(
        'preferences/',
        views.preferences,
        name='preferences'
    ),
    path(
        'whatsapp/<str:number>/',
        views.whatsapp_order,
        name='whatsapp'
    ),
]
