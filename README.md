# Vehicle Service Center Management System (Django)

A Django + SQLite project for managing a vehicle service center:
Customers, Vehicles, Service Records, and Bills, with a Bootstrap 5
admin-style dashboard. Built for clarity and simplicity (BSc CSIT
college project scale) while staying clean and well organized.

## Tech Stack
- Django 5.x
- SQLite (default, zero config)
- Django's built-in authentication (login/logout)
- Bootstrap 5 + Bootstrap Icons (via CDN — no npm/build step needed)
- Function-based views, ModelForms — no DRF, no AJAX, no extra JS frameworks

## Project Structure
```
VehicleServiceCenter/
├── manage.py
├── requirements.txt
├── VehicleServiceCenter/       # project settings, urls, wsgi/asgi
├── servicecenter/              # single app: models, views, forms, admin, urls
│   ├── migrations/
│   └── management/commands/load_sample_data.py
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── partials/pagination.html
│   ├── customers/
│   ├── vehicles/
│   ├── services/
│   └── bills/
└── static/css/style.css
```

> Note: the spec suggested optionally splitting into `customers`, `vehicles`,
> `services`, `bills` apps. This build uses a **single app** (`servicecenter`)
> instead, per the spec's own "or create a single app" option — it keeps
> imports, URLs, and settings simpler for a college project while every
> module (Customer/Vehicle/ServiceRecord/Bill) still has its own model,
> form, views, and templates folder.

## Setup Instructions (Windows PowerShell)

```powershell
cd VehicleServiceCenter

# Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# If activation is blocked, run this once then retry:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install Django
pip install -r requirements.txt

# Apply migrations (creates db.sqlite3 + all tables)
python manage.py migrate

# Create a superuser (for login + /admin/)
python manage.py createsuperuser

# Optional: load sample customers/vehicles/services/bills
python manage.py load_sample_data

# Run the development server
python manage.py runserver
```

## Setup Instructions (macOS/Linux)

```bash
cd VehicleServiceCenter
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py load_sample_data   # optional
python manage.py runserver
```

Then open:
- App: **http://127.0.0.1:8000/** (redirects to login)
- Admin: **http://127.0.0.1:8000/admin/**

## Logging In
There is no public self-signup page (only Django's built-in login/logout,
as requested). To log in:
1. Use the superuser account you created with `createsuperuser`, **or**
2. Create additional users via `/admin/` → Authentication and Authorization
   → Users → Add user. Any such user can log in and use the dashboard/CRUD
   pages (only `/admin/` itself requires staff/superuser status).

## Models
- **Customer** — full_name, phone, email, address
- **Vehicle** — customer (FK), vehicle_number (unique), brand, model,
  manufacture_year, color
- **ServiceRecord** — vehicle (FK), service_date, service_type,
  mechanic_name, description, service_cost, status (Pending/In Progress/Completed)
- **Bill** — service_record (OneToOne), bill_date, labor_charge,
  parts_charge, tax, total_amount (auto-calculated = labor + parts + tax)

> Note: Django auto-creates an `id` primary key for every model. Each model
> also exposes a `customer_id` / `vehicle_id` / `service_id` / `bill_id`
> property (an alias for `id`) so templates can display friendly ID labels
> exactly as named in the spec.

## Features
- **Dashboard** — Total Customers, Vehicles, Services, Completed Services,
  Pending Services, Total Revenue (sum of all bill totals) — shown as
  color-coded Bootstrap cards.
- **Customers** — list, add, edit, delete, search by name, pagination (10/page).
- **Vehicles** — list, add, edit, delete, search by vehicle number, pagination.
- **Services** — list, add, edit, delete, filter by status, search by vehicle
  number, pagination.
- **Bills** — generate, view detail, edit, delete; total_amount is calculated
  automatically on save (not editable directly).
- **Auth** — login required on every page except the login screen itself.
- **UI** — top navbar + sidebar admin layout, Bootstrap Icons, responsive
  (sidebar collapses into a toggle button on small screens), success/error
  messages, delete confirmation pages, styled forms.

## Notes
- All views are function-based, decorated with `@login_required`.
- All forms are Django `ModelForm`s with Bootstrap classes on widgets.
- No JavaScript beyond Bootstrap's own bundle (needed only for dismissible
  alerts and the mobile sidebar toggle).
- To reset/regenerate migrations after changing `models.py`, delete
  `servicecenter/migrations/0001_initial.py` and run
  `python manage.py makemigrations servicecenter`.
