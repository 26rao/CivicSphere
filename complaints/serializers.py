"""
complaints/serializers.py
--------------------------
DRF serializers for the Complaint model.

  ComplaintCreateSerializer   — validates POST input
  ComplaintDetailSerializer   — full read-back (used for POST response + GET /id/)
  ComplaintListSerializer     — condensed listing (GET /complaints/)
  StatusUpdateSerializer      — PATCH /complaint/<id>/status/
"""
from rest_framework import serializers
from .models import Complaint


class ComplaintCreateSerializer(serializers.ModelSerializer):
    """
    Validates incoming complaint submission from the frontend.
    Only exposes fields the user/Adya's frontend should send.
    """

    class Meta:
        model = Complaint
        fields = ["title", "description", "image"]
        extra_kwargs = {
            "image": {"required": False, "allow_null": True},
        }

    def validate_title(self, value: str) -> str:
        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                "Title must be at least 5 characters long."
            )
        return value.strip()

    def validate_description(self, value: str) -> str:
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "Description must be at least 10 characters long."
            )
        return value.strip()


class ComplaintDetailSerializer(serializers.ModelSerializer):
    """
    Full serializer — returned in POST response and GET /complaint/<id>/.
    Includes all ML outputs.
    """
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    duplicate_of_id = serializers.UUIDField(source="duplicate_of.id", read_only=True, allow_null=True)

    class Meta:
        model = Complaint
        fields = [
            "id",
            "title",
            "description",
            "image",
            "category",
            "category_display",
            "technician_type",
            "technician_name",
            "work_order",
            "is_duplicate",
            "duplicate_of_id",
            "image_label",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ComplaintListSerializer(serializers.ModelSerializer):
    """
    Condensed serializer for list views.
    """
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Complaint
        fields = [
            "id",
            "title",
            "category",
            "technician_name",
            "is_duplicate",
            "status",
            "status_display",
            "created_at",
        ]


class StatusUpdateSerializer(serializers.Serializer):
    """Used for PATCH /api/complaint/<id>/status/"""
    status = serializers.ChoiceField(choices=Complaint.Status.choices)
