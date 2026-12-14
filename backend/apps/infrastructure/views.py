"""ViewSets for ServerNode and ManagedApplication CRUD APIs."""

from django.db.models import ProtectedError
from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.core.permissions import IsAdminOrOperatorOrReadOnly

from .models import ManagedApplication, ServerNode
from .serializers import ManagedApplicationSerializer, ServerNodeSerializer


class ServerNodeViewSet(viewsets.ModelViewSet):
    """CRUD API for monitored server nodes."""

    queryset = ServerNode.objects.all()
    serializer_class = ServerNodeSerializer
    permission_classes = (IsAdminOrOperatorOrReadOnly,)

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        return queryset

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Cannot delete a server node that still has registered applications."},
                status=status.HTTP_409_CONFLICT,
            )


class ManagedApplicationViewSet(viewsets.ModelViewSet):
    """CRUD API for registered Docker Swarm applications."""

    queryset = ManagedApplication.objects.select_related("server_node").all()
    serializer_class = ManagedApplicationSerializer
    permission_classes = (IsAdminOrOperatorOrReadOnly,)

    def get_queryset(self):
        queryset = super().get_queryset()
        server_node_id = self.request.query_params.get("server_node")
        health_status = self.request.query_params.get("health_status")
        is_active = self.request.query_params.get("is_active")

        if server_node_id:
            queryset = queryset.filter(server_node_id=server_node_id)
        if health_status:
            queryset = queryset.filter(health_status=health_status.upper())
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() in ("1", "true", "yes"))
        return queryset
