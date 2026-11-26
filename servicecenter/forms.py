"""
servicecenter/forms.py

ModelForms for all four models plus a user-creation form for staff accounts.
Bootstrap 5 classes ('form-control', 'form-select') are added via widget
attrs so forms look good with minimal template code.
"""

from django import forms
from django.contrib.auth.models import User
from .models import Customer, Vehicle, ServiceRecord, Bill


# Common CSS class applied to text/number/date/email inputs and textareas.
TEXT_INPUT_CLASS = 'form-control'
SELECT_CLASS = 'form-select'


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone', 'email', 'address']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Full name'}),
            'phone': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Phone number'}),
            'email': forms.EmailInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Email address'}),
            'address': forms.Textarea(attrs={'class': TEXT_INPUT_CLASS, 'rows': 3}),
        }

    def clean_phone(self):
        """Basic validation: digits, spaces, '+' and '-' only, min length 7."""
        phone = self.cleaned_data['phone']
        cleaned = phone.replace(' ', '').replace('-', '').replace('+', '')
        if not cleaned.isdigit():
            raise forms.ValidationError('Enter a valid phone number.')
        if len(cleaned) < 7:
            raise forms.ValidationError('Phone number is too short.')
        return phone


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['customer', 'vehicle_number', 'brand', 'model', 'manufacture_year', 'color']
        widgets = {
            'customer': forms.Select(attrs={'class': SELECT_CLASS}),
            'vehicle_number': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'e.g. BA 12 PA 3456'}),
            'brand': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'e.g. Toyota'}),
            'model': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'e.g. Corolla'}),
            'manufacture_year': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASS}),
            'color': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS}),
        }


class ServiceRecordForm(forms.ModelForm):
    class Meta:
        model = ServiceRecord
        fields = ['vehicle', 'service_date', 'service_type', 'mechanic_name', 'description', 'service_cost', 'status']
        widgets = {
            'vehicle': forms.Select(attrs={'class': SELECT_CLASS}),
            'service_date': forms.DateInput(attrs={'class': TEXT_INPUT_CLASS, 'type': 'date'}),
            'service_type': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'e.g. Oil Change'}),
            'mechanic_name': forms.TextInput(attrs={'class': TEXT_INPUT_CLASS}),
            'description': forms.Textarea(attrs={'class': TEXT_INPUT_CLASS, 'rows': 3}),
            'service_cost': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASS, 'step': '0.01'}),
            'status': forms.Select(attrs={'class': SELECT_CLASS}),
        }


class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        # total_amount is auto-calculated in Bill.save(), so it's excluded here.
        fields = ['service_record', 'bill_date', 'labor_charge', 'parts_charge', 'tax']
        widgets = {
            'service_record': forms.Select(attrs={'class': SELECT_CLASS}),
            'bill_date': forms.DateInput(attrs={'class': TEXT_INPUT_CLASS, 'type': 'date'}),
            'labor_charge': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASS, 'step': '0.01'}),
            'parts_charge': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASS, 'step': '0.01'}),
            'tax': forms.NumberInput(attrs={'class': TEXT_INPUT_CLASS, 'step': '0.01'}),
        }


class StaffCreateForm(forms.Form):
    """Form for admins to create a new staff account."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Username'}),
    )
    first_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Last name'}),
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Email address'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Password'}),
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': TEXT_INPUT_CLASS, 'placeholder': 'Confirm password'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("A user with this username already exists.")
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

    def save(self):
        return User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data.get('email', ''),
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data.get('first_name', ''),
            last_name=self.cleaned_data.get('last_name', ''),
        )
