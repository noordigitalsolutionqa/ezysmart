from accounts.premium import premium_account
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [

    path('register/', views.register, name='register'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path('', premium_account, name='dashboard'),

    path('profile/', views.edit_profile, name='profile'),

    path(
        'address/add/',
        views.address_save,
        name='address_add'
    ),

    path(
        'address/<int:pk>/edit/',
        views.address_save,
        name='address_edit'
    ),

    path(
        'address/<int:pk>/delete/',
        views.delete_address,
        name='address_delete'
    ),

    path(
        'password/change/',
        auth_views.PasswordChangeView.as_view(
            template_name='accounts/password_change.html',
            success_url=reverse_lazy('accounts:dashboard')
        ),
        name='password_change'
    ),
]

