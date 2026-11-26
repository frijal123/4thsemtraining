"""
servicecenter/management/commands/load_sample_data.py

Optional helper command to populate the database with a few
sample customers, vehicles, services, and bills for quick testing.

Run with:
    python manage.py load_sample_data
"""

from datetime import date, timedelta
from django.core.management.base import BaseCommand
from servicecenter.models import Customer, Vehicle, ServiceRecord, Bill


class Command(BaseCommand):
    help = 'Loads sample customers, vehicles, services, and bills into the database.'

    def handle(self, *args, **options):
        # Sample Customers
        cust1, _ = Customer.objects.get_or_create(
            full_name='Ramesh Shrestha', phone='9841234567',
            defaults={'email': 'ramesh@example.com', 'address': 'Kathmandu'}
        )
        cust2, _ = Customer.objects.get_or_create(
            full_name='Sita Gurung', phone='9812345678',
            defaults={'email': 'sita@example.com', 'address': 'Pokhara'}
        )

        # Sample Vehicles
        veh1, _ = Vehicle.objects.get_or_create(
            vehicle_number='BA 12 PA 3456',
            defaults={'customer': cust1, 'brand': 'Toyota', 'model': 'Corolla',
                      'manufacture_year': 2018, 'color': 'White'}
        )
        veh2, _ = Vehicle.objects.get_or_create(
            vehicle_number='GA 5 KHA 7890',
            defaults={'customer': cust2, 'brand': 'Honda', 'model': 'CBR',
                      'manufacture_year': 2021, 'color': 'Red'}
        )

        # Sample Service Records
        service1, _ = ServiceRecord.objects.get_or_create(
            vehicle=veh1, service_type='Oil Change',
            defaults={'service_date': date.today() - timedelta(days=3),
                      'mechanic_name': 'Hari Bahadur', 'description': 'Full synthetic oil change',
                      'service_cost': 1500, 'status': 'Completed'}
        )
        service2, _ = ServiceRecord.objects.get_or_create(
            vehicle=veh2, service_type='Brake Inspection',
            defaults={'service_date': date.today(), 'mechanic_name': 'Kumar Tamang',
                      'description': 'Front brake pad replacement', 'service_cost': 2500,
                      'status': 'Pending'}
        )

        # Sample Bill (only for the completed service)
        Bill.objects.get_or_create(
            service_record=service1,
            defaults={'bill_date': date.today() - timedelta(days=3),
                      'labor_charge': 500, 'parts_charge': 1000, 'tax': 150}
        )

        self.stdout.write(self.style.SUCCESS('Sample data loaded successfully.'))
