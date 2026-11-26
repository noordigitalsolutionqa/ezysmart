from wishlist.premium import premium_wishlist
from django.urls import path
from . import views

app_name = 'wishlist'

urlpatterns = [
    path("", premium_wishlist, name="detail"),
    path('add/<int:pk>/', views.add, name='add'),
    path('remove/<int:pk>/', views.remove, name='remove'),
]

