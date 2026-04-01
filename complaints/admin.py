from django.contrib import admin
from .models import Complaint


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "category",
        "technician_name",
        "is_duplicate",
        "status",
        "created_at",
    ]
    list_filter = ["category", "status", "is_duplicate", "created_at"]
    search_fields = ["title", "description", "technician_name"]
    readonly_fields = [
        "id",
        "category",
        "technician_type",
        "technician_name",
        "work_order",
        "is_duplicate",
        "duplicate_of",
        "image_label",
        "ai_confidence",
        "duplicate_probability",
        "created_at",
        "updated_at",
    ]
    ordering = ["-created_at"]
    list_per_page = 30

    fieldsets = (
        ("Complainant Input", {
            "fields": ("id", "title", "description", "image"),
        }),
        ("ML Decision Outputs", {
            "fields": (
                "category",
                "ai_confidence",
                "technician_type",
                "technician_name",
                "work_order",
            ),
        }),
        ("Validation (Adya's Layer)", {
            "fields": (
                "is_duplicate",
                "duplicate_probability",
                "duplicate_of",
                "image_label",
            ),
        }),
        ("Status & Timestamps", {
            "fields": ("status", "created_at", "updated_at"),
        }),
    )
