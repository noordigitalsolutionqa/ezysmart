from django.urls import path
from . import views

app_name = 'loyalty'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path(
        'referral/apply/',
        views.apply_referral,
        name='apply_referral'
    ),
]
