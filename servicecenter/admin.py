"""
servicecenter/admin.py

Registers all four models with the Django admin site.
"""

from django.contrib import admin
from .models import Customer, Vehicle, ServiceRecord, Bill


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email')
    search_fields = ('full_name', 'phone')


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('vehicle_number', 'brand', 'model', 'customer', 'manufacture_year')
    search_fields = ('vehicle_number', 'brand', 'model')
    list_filter = ('brand',)


@admin.register(ServiceRecord)
class ServiceRecordAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'service_type', 'service_date', 'status', 'service_cost')
    list_filter = ('status',)
    search_fields = ('vehicle__vehicle_number', 'service_type')


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('service_record', 'bill_date', 'total_amount')
    search_fields = ('service_record__vehicle__vehicle_number',)
