"""WSGI entrypoint for the external sample Django application."""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sample_project.wsgi")
os.environ["DJANGO_SETTINGS_MODULE"] = "sample_project.settings"
application = get_wsgi_application()
