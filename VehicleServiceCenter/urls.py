"""
VehicleServiceCenter/urls.py

Root URL configuration. Delegates all app-specific URLs to servicecenter.urls.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('servicecenter.urls')),
]
