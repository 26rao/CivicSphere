"""
complaints/views.py
--------------------
REST API views for the CivicSphere complaint pipeline.

Endpoints:
  POST   /api/complaint/               → Submit + process a new complaint
  GET    /api/complaints/              → Paginated list of all complaints
  GET    /api/complaint/<id>/          → Full detail of a single complaint
  PATCH  /api/complaint/<id>/status/   → Update complaint status
"""
import logging
import os

from rest_framework import status
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination

from .models import Complaint
from .serializers import (
    ComplaintCreateSerializer,
    ComplaintDetailSerializer,
    ComplaintListSerializer,
    StatusUpdateSerializer,
)
from ml.classifier import classify
from ml.technician import assign_technician
from ml.work_order import generate_work_order
from ml.stubs import check_duplicate, validate_image

logger = logging.getLogger(__name__)


# ── Pagination ────────────────────────────────────────────────────────────────
class ComplaintPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


# ── POST /api/complaint/ ──────────────────────────────────────────────────────
class SubmitComplaintView(APIView):
    """
    Full pipeline endpoint:
      1. Validate input
      2. Run Adya's stubs (duplicate check + image validation)
      3. Classify complaint → category
      4. Assign technician
      5. Generate work order
      6. Save and return 201
    """
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request: Request) -> Response:
        # ── Step 1: Validate input ────────────────────────────────────────────
        create_serializer = ComplaintCreateSerializer(data=request.data)
        if not create_serializer.is_valid():
            return Response(
                {"errors": create_serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated = create_serializer.validated_data
        title: str = validated["title"]
        description: str = validated["description"]
        image = validated.get("image")

        combined_text = f"{title}. {description}"
        logger.info("New complaint received: '%s'", title)

        # ── Step 2a: Duplicate Detection (Adya's stub) ────────────────────────
        dup_result = check_duplicate(combined_text)
        is_duplicate: bool = dup_result.get("is_duplicate", False)
        duplicate_of_id: str | None = dup_result.get("duplicate_of")

        # Resolve the duplicate FK if an ID is given
        duplicate_obj = None
        if is_duplicate and duplicate_of_id:
            try:
                duplicate_obj = Complaint.objects.get(id=duplicate_of_id)
            except Complaint.DoesNotExist:
                logger.warning("Duplicate ref ID %s not found; ignoring.", duplicate_of_id)
                duplicate_obj = None

        # ── Step 2b: Image Validation (Adya's stub) ───────────────────────────
        image_label = ""
        if image:
            # Save temporarily to get a filesystem path
            temp_path = image.temporary_file_path() if hasattr(image, "temporary_file_path") else ""
            img_result = validate_image(temp_path)
            image_label = img_result.get("label", "")
            if not img_result.get("valid", True):
                logger.warning("Image validation failed: %s", img_result.get("message"))
                # We don't block submission — just record the label

        # ── Step 3: Classify ──────────────────────────────────────────────────
        category = classify(combined_text)
        logger.info("Complaint classified as: %s", category)

        # ── Step 4: Assign Technician ─────────────────────────────────────────
        technician = assign_technician(category)
        logger.info("Technician assigned: %s (%s)", technician["name"], technician["type"])

        # ── Step 5: Generate Work Order ───────────────────────────────────────
        # We generate a temporary work order first (without UUID), then update after save
        work_order_text = generate_work_order(
            category=category,
            description=description,
            technician=technician,
        )

        # ── Step 6: Save to DB ────────────────────────────────────────────────
        complaint = Complaint.objects.create(
            title=title,
            description=description,
            image=image,
            category=category,
            technician_type=technician["type"],
            technician_name=technician["name"],
            work_order=work_order_text,
            is_duplicate=is_duplicate,
            duplicate_of=duplicate_obj,
            image_label=image_label,
            status=Complaint.Status.OPEN,
        )

        # Update work order with the real complaint ID
        complaint.work_order = generate_work_order(
            category=category,
            description=description,
            technician=technician,
            complaint_id=str(complaint.id),
        )
        complaint.save(update_fields=["work_order"])

        logger.info("Complaint saved with ID: %s", complaint.id)

        return Response(
            ComplaintDetailSerializer(complaint).data,
            status=status.HTTP_201_CREATED,
        )


# ── GET /api/complaints/ ──────────────────────────────────────────────────────
class ComplaintListView(APIView):
    """
    Return a paginated list of all complaints, newest first.
    Supports optional filtering via query params:
      ?category=Water
      ?status=OPEN
      ?is_duplicate=false
    """

    def get(self, request: Request) -> Response:
        queryset = Complaint.objects.all()

        # Optional filters
        category = request.query_params.get("category")
        if category:
            queryset = queryset.filter(category=category)

        comp_status = request.query_params.get("status")
        if comp_status:
            queryset = queryset.filter(status=comp_status.upper())

        is_dup = request.query_params.get("is_duplicate")
        if is_dup is not None:
            queryset = queryset.filter(is_duplicate=is_dup.lower() == "true")

        paginator = ComplaintPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ComplaintListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


# ── GET /api/complaint/<id>/ ──────────────────────────────────────────────────
class ComplaintDetailView(APIView):
    """
    Return full detail of a single complaint by UUID.
    """

    def get(self, request: Request, complaint_id: str) -> Response:
        try:
            complaint = Complaint.objects.get(id=complaint_id)
        except Complaint.DoesNotExist:
            return Response(
                {"error": f"Complaint '{complaint_id}' not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except Exception:
            return Response(
                {"error": "Invalid complaint ID format."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            ComplaintDetailSerializer(complaint).data,
            status=status.HTTP_200_OK,
        )


# ── PATCH /api/complaint/<id>/status/ ─────────────────────────────────────────
class ComplaintStatusUpdateView(APIView):
    """
    Update complaint status: OPEN → IN_PROGRESS → RESOLVED
    Body: {"status": "IN_PROGRESS"}
    """

    def patch(self, request: Request, complaint_id: str) -> Response:
        try:
            complaint = Complaint.objects.get(id=complaint_id)
        except Complaint.DoesNotExist:
            return Response(
                {"error": f"Complaint '{complaint_id}' not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = StatusUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_status = serializer.validated_data["status"]
        complaint.status = new_status
        complaint.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "id": str(complaint.id),
                "status": complaint.status,
                "message": f"Status updated to {complaint.get_status_display()}.",
            },
            status=status.HTTP_200_OK,
        )
