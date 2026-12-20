"""Serializers for application registration, management, and key regeneration."""

from rest_framework import serializers

from apps.infrastructure.models import ManagedApplication

from .services import assign_new_api_key


class ApplicationSerializer(serializers.ModelSerializer):
    """Read/update serializer for ManagedApplication (never exposes api_key_hash)."""

    owner_username = serializers.CharField(source="owner.username", read_only=True, default=None)
    status = serializers.ChoiceField(
        choices=[("ACTIVE", "ACTIVE"), ("INACTIVE", "INACTIVE")],
        required=False,
    )

    class Meta:
        model = ManagedApplication
        fields = (
            "id",
            "app_id",
            "name",
            "description",
            "app_type",
            "owner",
            "owner_username",
            "api_key_prefix",
            "api_key_created_at",
            "status",
            "is_active",
            "health_check_url",
            "health_status",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "app_id",
            "owner",
            "owner_username",
            "api_key_prefix",
            "api_key_created_at",
            "health_status",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["status"] = "ACTIVE" if instance.is_active else "INACTIVE"
        return data

    def validate(self, attrs):
        status_value = attrs.pop("status", None)
        if status_value is not None:
            attrs["is_active"] = status_value == "ACTIVE"
        return attrs


class ApplicationCreateSerializer(ApplicationSerializer):
    """Creates an application and returns the one-time raw api_key in the response."""

    api_key = serializers.CharField(read_only=True)

    class Meta(ApplicationSerializer.Meta):
        fields = ApplicationSerializer.Meta.fields + ("api_key",)

    def create(self, validated_data):
        raw_key = None
        application = ManagedApplication(**validated_data)
        raw_key = assign_new_api_key(application, save=False)
        application.save()
        application._raw_api_key = raw_key
        return application

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if hasattr(instance, "_raw_api_key"):
            data["api_key"] = instance._raw_api_key
        return data
