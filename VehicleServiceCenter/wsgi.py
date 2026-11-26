"""
WSGI config for VehicleServiceCenter project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'VehicleServiceCenter.settings')

application = get_wsgi_application()
