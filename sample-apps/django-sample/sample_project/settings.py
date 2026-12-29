"""Settings for the external sample Django application."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "sample-django-dev-only-secret")
DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() in ("1", "true", "yes")
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
]

MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
    "server_monitor.middleware.DjangoMonitorMiddleware",
]

ROOT_URLCONF = "sample_project.urls"
WSGI_APPLICATION = "sample_project.wsgi.application"
DATABASES = {}
USE_TZ = True

SERVER_MONITOR_CONFIG = {
    "application_id": os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000001"),
    "api_key": os.environ.get("MONITOR_API_KEY", "sm_sample.placeholder_key"),
    "api_base_url": os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
    "interval_seconds": float(os.environ.get("MONITOR_INTERVAL_SECONDS", "15")),
    "metric_scope": os.environ.get("MONITOR_METRIC_SCOPE", "APPLICATION"),
    "enabled": os.environ.get("MONITOR_ENABLED", "True").lower() in ("1", "true", "yes"),
}
