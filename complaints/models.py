import uuid
from django.db import models


class Complaint(models.Model):
  

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"

    class Category(models.TextChoices):
        WATER = "Water", "Water"
        GARBAGE = "Garbage", "Garbage"
        ELECTRICITY = "Electricity", "Electricity"
        ROAD = "Road", "Road"
        SEWAGE = "Sewage", "Sewage"
        OTHER = "Other", "Other"

    # --- Primary key ---
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # --- Complainant input ---
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to="complaint_images/", null=True, blank=True)

    # --- ML outputs (Neha) ---
    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        default=Category.OTHER,
    )
    technician_type = models.CharField(max_length=100, blank=True, default="")
    technician_name = models.CharField(max_length=100, blank=True, default="")
    work_order = models.TextField(blank=True, default="")

    # --- Validation outputs (Adya's stubs) ---
    is_duplicate = models.BooleanField(default=False)
    duplicate_of = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="duplicates",
    )
    image_label = models.CharField(max_length=100, blank=True, default="")
    ai_confidence = models.FloatField(
        default=0.0,
        help_text="Classifier confidence for predicted category (0–1).",
    )
    duplicate_probability = models.FloatField(
        default=0.0,
        help_text="Semantic similarity score vs existing complaints (0–1).",
    )

    # --- Status ---
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
    )

    # --- Timestamps ---
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Complaint"
        verbose_name_plural = "Complaints"

    def __str__(self):
        return f"[{self.category}] {self.title} — {self.status}"
