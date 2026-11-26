from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('upi/<str:number>/', views.payment_page, name='upi'),
    path('qr/<str:number>/', views.payment_qr, name='qr'),
    path('submit/<str:number>/', views.submit_reference, name='submit'),
]
