from django.urls import path
from . import views

app_name = 'accounting'

urlpatterns = [
    path('', views.overview, name='overview'),
    path('invoice/<int:pk>/', views.invoice_detail, name='invoice'),
    path('export/invoices/', views.export_invoices, name='export'),
]
