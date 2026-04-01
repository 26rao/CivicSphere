
from rest_framework import serializers
from .models import Complaint


class ComplaintCreateSerializer(serializers.ModelSerializer):
    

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
   
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    category_display = serializers.CharField(source="get_category_display", read_only=True)
    duplicate_of_id = serializers.UUIDField(source="duplicate_of.id", read_only=True, allow_null=True)
    image_url = serializers.SerializerMethodField()

    def get_image_url(self, obj: Complaint) -> str | None:
        if not obj.image or not obj.image.name:
            return None
        request = self.context.get("request")
        url = obj.image.url
        if request:
            return request.build_absolute_uri(url)
        return url

    class Meta:
        model = Complaint
        fields = [
            "id",
            "title",
            "description",
            "image",
            "image_url",
            "category",
            "category_display",
            "technician_type",
            "technician_name",
            "work_order",
            "is_duplicate",
            "duplicate_of_id",
            "image_label",
            "ai_confidence",
            "duplicate_probability",
            "status",
            "status_display",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ComplaintListSerializer(serializers.ModelSerializer):
    
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    image_url = serializers.SerializerMethodField()
    has_image = serializers.SerializerMethodField()

    def get_image_url(self, obj: Complaint) -> str | None:
        if not obj.image or not obj.image.name:
            return None
        request = self.context.get("request")
        url = obj.image.url
        if request:
            return request.build_absolute_uri(url)
        return url

    def get_has_image(self, obj: Complaint) -> bool:
        return bool(obj.image and obj.image.name)

    class Meta:
        model = Complaint
        fields = [
            "id",
            "title",
            "category",
            "technician_name",
            "is_duplicate",
            "ai_confidence",
            "duplicate_probability",
            "status",
            "status_display",
            "has_image",
            "image_url",
            "created_at",
        ]


class StatusUpdateSerializer(serializers.Serializer):
   
    status = serializers.ChoiceField(choices=Complaint.Status.choices)
