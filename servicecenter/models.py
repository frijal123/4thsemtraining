"""
servicecenter/models.py

Four models for the Vehicle Service Center Management System:
Customer, Vehicle, ServiceRecord, and Bill.

Note: Django automatically creates an auto-incrementing primary key
field named 'id' for every model, so we don't need to declare
customer_id / vehicle_id / service_id / bill_id manually - 'id' does
the same job. We add a small property on each model so templates/
code can refer to e.g. customer.customer_id if desired.
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import date


class Customer(models.Model):
    """A customer who brings vehicles in for service."""

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    address = models.TextField()

    class Meta:
        ordering = ['full_name']

    @property
    def customer_id(self):
        return self.id

    def __str__(self):
        return self.full_name


class Vehicle(models.Model):
    """A vehicle belonging to one customer."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='vehicles')
    vehicle_number = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    manufacture_year = models.PositiveIntegerField(
        validators=[MinValueValidator(1980), MaxValueValidator(date.today().year)]
    )
    color = models.CharField(max_length=30)

    class Meta:
        ordering = ['-id']

    @property
    def vehicle_id(self):
        return self.id

    def __str__(self):
        return f"{self.vehicle_number} - {self.brand} {self.model}"


class ServiceRecord(models.Model):
    """A service performed (or pending) on a vehicle."""

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='services')
    service_date = models.DateField()
    service_type = models.CharField(max_length=100)
    mechanic_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    service_cost = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Pending')

    class Meta:
        ordering = ['-service_date']

    @property
    def service_id(self):
        return self.id

    def __str__(self):
        return f"{self.vehicle.vehicle_number} - {self.service_type} ({self.status})"


class Bill(models.Model):
    """A bill generated for a completed (or in-progress) service record."""

    service_record = models.OneToOneField(ServiceRecord, on_delete=models.CASCADE, related_name='bill')
    bill_date = models.DateField()
    labor_charge = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    parts_charge = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    tax = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0)

    class Meta:
        ordering = ['-bill_date']

    @property
    def bill_id(self):
        return self.id

    def save(self, *args, **kwargs):
        # Auto-calculate total_amount every time the bill is saved.
        self.total_amount = (self.labor_charge or 0) + (self.parts_charge or 0) + (self.tax or 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bill #{self.id} - {self.service_record.vehicle.vehicle_number}"
