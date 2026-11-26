"""
servicecenter/urls.py

All application URLs, included from the project's root urls.py.
"""

from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    # Auth
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    # Dashboard (home page)
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard_alt'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_create, name='customer_create'),
    path('customers/edit/<int:pk>/', views.customer_update, name='customer_update'),
    path('customers/delete/<int:pk>/', views.customer_delete, name='customer_delete'),

    # Vehicles
    path('vehicles/', views.vehicle_list, name='vehicle_list'),
    path('vehicles/add/', views.vehicle_create, name='vehicle_create'),
    path('vehicles/edit/<int:pk>/', views.vehicle_update, name='vehicle_update'),
    path('vehicles/delete/<int:pk>/', views.vehicle_delete, name='vehicle_delete'),

    # Services
    path('services/', views.service_list, name='service_list'),
    path('services/add/', views.service_create, name='service_create'),
    path('services/edit/<int:pk>/', views.service_update, name='service_update'),
    path('services/delete/<int:pk>/', views.service_delete, name='service_delete'),

    # Bills
    path('bills/', views.bill_list, name='bill_list'),
    path('bills/add/', views.bill_create, name='bill_create'),
    path('bills/view/<int:pk>/', views.bill_detail, name='bill_detail'),
    path('bills/edit/<int:pk>/', views.bill_update, name='bill_update'),
    path('bills/delete/<int:pk>/', views.bill_delete, name='bill_delete'),

    # Staff Management (Admin only)
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/add/', views.staff_create, name='staff_create'),
    path('staff/delete/<int:pk>/', views.staff_delete, name='staff_delete'),
]
