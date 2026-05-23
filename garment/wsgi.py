"""
WSGI config for garment project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "garment.settings")
application = get_wsgi_application()