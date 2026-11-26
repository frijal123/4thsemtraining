"""
servicecenter/views.py

All views are simple function-based views, each protected with
@login_required. Every list view supports pagination (10 per page).

Role-based access:
  - Admin (superuser or in 'Admin' group): full access to everything.
  - Staff (in 'Staff' group): can view, add, update, generate bills.
    Cannot delete records or manage staff accounts.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.http import HttpResponseForbidden
from functools import wraps

from .models import Customer, Vehicle, ServiceRecord, Bill
from .forms import (
    CustomerForm, VehicleForm, ServiceRecordForm, BillForm,
    StaffCreateForm,
)

PAGE_SIZE = 10


# ------------------------------
# Role helpers
# ------------------------------
def is_admin_user(user):
    """Return True if the user is a superuser or belongs to the 'Admin' group."""
    return user.is_superuser or user.groups.filter(name='Admin').exists()


def is_staff_user(user):
    """Return True if the user belongs to the 'Staff' group."""
    return user.groups.filter(name='Staff').exists()


def admin_required(view_func):
    """Decorator: only superusers and Admin-group members may access."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not is_admin_user(request.user):
            return HttpResponseForbidden("You do not have permission to access this page.")
        return view_func(request, *args, **kwargs)
    return _wrapped


# ------------------------------
# Auth
# ------------------------------
class CustomLoginView(LoginView):
    """Uses Django's built-in LoginView with our own Bootstrap template."""
    template_name = 'login.html'


# ------------------------------
# Dashboard
# ------------------------------
@login_required
def dashboard(request):
    total_customers = Customer.objects.count()
    total_vehicles = Vehicle.objects.count()
    total_services = ServiceRecord.objects.count()
    completed_services = ServiceRecord.objects.filter(status='Completed').count()
    pending_services = ServiceRecord.objects.filter(status='Pending').count()
    total_revenue = Bill.objects.aggregate(total=Sum('total_amount'))['total'] or 0

    context = {
        'total_customers': total_customers,
        'total_vehicles': total_vehicles,
        'total_services': total_services,
        'completed_services': completed_services,
        'pending_services': pending_services,
        'total_revenue': total_revenue,
    }
    return render(request, 'dashboard.html', context)


# ------------------------------
# Customer CRUD
# ------------------------------
@login_required
def customer_list(request):
    query = request.GET.get('q', '').strip()
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(full_name__icontains=query)

    paginator = Paginator(customers, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'customers/customer_list.html', {
        'page_obj': page_obj,
        'query': query,
    })


@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer added successfully.')
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Add Customer'})


@login_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer updated successfully.')
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Edit Customer'})


@admin_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, 'Customer deleted successfully.')
        return redirect('customer_list')
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})


# ------------------------------
# Vehicle CRUD
# ------------------------------
@login_required
def vehicle_list(request):
    query = request.GET.get('q', '').strip()
    vehicles = Vehicle.objects.select_related('customer').all()
    if query:
        vehicles = vehicles.filter(vehicle_number__icontains=query)

    paginator = Paginator(vehicles, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'vehicles/vehicle_list.html', {
        'page_obj': page_obj,
        'query': query,
    })


@login_required
def vehicle_create(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vehicle added successfully.')
            return redirect('vehicle_list')
    else:
        form = VehicleForm()
    return render(request, 'vehicles/vehicle_form.html', {'form': form, 'title': 'Add Vehicle'})


@login_required
def vehicle_update(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vehicle updated successfully.')
            return redirect('vehicle_list')
    else:
        form = VehicleForm(instance=vehicle)
    return render(request, 'vehicles/vehicle_form.html', {'form': form, 'title': 'Edit Vehicle'})


@admin_required
def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, 'Vehicle deleted successfully.')
        return redirect('vehicle_list')
    return render(request, 'vehicles/vehicle_confirm_delete.html', {'vehicle': vehicle})


# ------------------------------
# Service Record CRUD
# ------------------------------
@login_required
def service_list(request):
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    services = ServiceRecord.objects.select_related('vehicle', 'vehicle__customer').all()
    if query:
        services = services.filter(vehicle__vehicle_number__icontains=query)
    if status:
        services = services.filter(status=status)

    paginator = Paginator(services, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'services/service_list.html', {
        'page_obj': page_obj,
        'query': query,
        'status': status,
        'status_choices': ServiceRecord.STATUS_CHOICES,
    })


@login_required
def service_create(request):
    if request.method == 'POST':
        form = ServiceRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service record added successfully.')
            return redirect('service_list')
    else:
        form = ServiceRecordForm()
    return render(request, 'services/service_form.html', {'form': form, 'title': 'Add Service'})


@login_required
def service_update(request, pk):
    service = get_object_or_404(ServiceRecord, pk=pk)
    if request.method == 'POST':
        form = ServiceRecordForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service record updated successfully.')
            return redirect('service_list')
    else:
        form = ServiceRecordForm(instance=service)
    return render(request, 'services/service_form.html', {'form': form, 'title': 'Edit Service'})


@admin_required
def service_delete(request, pk):
    service = get_object_or_404(ServiceRecord, pk=pk)
    if request.method == 'POST':
        service.delete()
        messages.success(request, 'Service record deleted successfully.')
        return redirect('service_list')
    return render(request, 'services/service_confirm_delete.html', {'service': service})


# ------------------------------
# Bill CRUD
# ------------------------------
@login_required
def bill_list(request):
    bills = Bill.objects.select_related('service_record', 'service_record__vehicle').all()

    paginator = Paginator(bills, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'bills/bill_list.html', {'page_obj': page_obj})


@login_required
def bill_detail(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    return render(request, 'bills/bill_detail.html', {'bill': bill})


@login_required
def bill_create(request):
    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bill generated successfully.')
            return redirect('bill_list')
    else:
        form = BillForm()
    return render(request, 'bills/bill_form.html', {'form': form, 'title': 'Generate Bill'})


@login_required
def bill_update(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    if request.method == 'POST':
        form = BillForm(request.POST, instance=bill)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bill updated successfully.')
            return redirect('bill_list')
    else:
        form = BillForm(instance=bill)
    return render(request, 'bills/bill_form.html', {'form': form, 'title': 'Edit Bill'})


@admin_required
def bill_delete(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    if request.method == 'POST':
        bill.delete()
        messages.success(request, 'Bill deleted successfully.')
        return redirect('bill_list')
    return render(request, 'bills/bill_confirm_delete.html', {'bill': bill})


# ------------------------------
# Staff Management (Admin only)
# ------------------------------
@admin_required
def staff_list(request):
    staff_users = User.objects.filter(is_superuser=False).order_by('username')

    paginator = Paginator(staff_users, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'staff/staff_list.html', {'page_obj': page_obj})


@admin_required
def staff_create(request):
    if request.method == 'POST':
        form = StaffCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            staff_group = Group.objects.get_or_create(name='Staff')[0]
            user.groups.add(staff_group)
            messages.success(request, f"Staff account '{user.username}' created successfully.")
            return redirect('staff_list')
    else:
        form = StaffCreateForm()
    return render(request, 'staff/staff_form.html', {'form': form, 'title': 'Create Staff Account'})


@admin_required
def staff_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('staff_list')
    if user.is_superuser:
        messages.error(request, "Cannot delete a superuser account.")
        return redirect('staff_list')
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"Staff account '{username}' deleted successfully.")
        return redirect('staff_list')
    return render(request, 'staff/staff_confirm_delete.html', {'staff_user': user})
