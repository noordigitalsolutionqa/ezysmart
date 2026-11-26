from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('<str:number>/cancel/', views.cancel_order, name='cancel'),
    path('<str:number>/return/', views.return_order, name='return'),
    path('<str:number>/receipt/', views.receipt, name='receipt'),

    path('', views.history, name='history'),
    path('checkout/', views.checkout, name='checkout'),
    path('success/<str:number>/', views.success, name='success'),
    path('<str:number>/', views.detail, name='detail'),
]
