"""URL routes for the external sample Django application."""

from django.http import JsonResponse
from django.urls import path


def health_view(request):
    return JsonResponse({"service": "django-sample", "status": "ok"})


urlpatterns = [
    path("health/", health_view, name="health"),
]
