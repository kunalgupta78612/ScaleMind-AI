"""URL routes for infrastructure resources."""

from rest_framework.routers import DefaultRouter

from .views import ManagedApplicationViewSet, ServerNodeViewSet

app_name = "infrastructure"

router = DefaultRouter()
router.register("servers", ServerNodeViewSet, basename="servernode")
router.register("applications", ManagedApplicationViewSet, basename="managedapplication")

urlpatterns = router.urls
