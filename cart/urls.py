from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.detail, name='detail'),
    path('add/<int:pk>/', views.add, name='add'),
    path('update/<str:key>/', views.update, name='update'),
    path('remove/<str:key>/', views.remove, name='remove'),
]
