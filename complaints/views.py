
import logging
import os
import tempfile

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
from ml.classifier import classify_with_confidence
from ml.technician import assign_technician
from ml.work_order import generate_work_order
from ml.duplicate import check_duplicate
from ml.image_validator import validate_image
from ml.chatbot import chatbot_response

logger = logging.getLogger(__name__)



class ComplaintPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 500



class SubmitComplaintView(APIView):
  
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request: Request) -> Response:
     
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
        existing_complaints = list(Complaint.objects.values("id", "title", "description"))
        existing_texts = [f"{row['title']}. {row['description']}" for row in existing_complaints]
        dup_result = check_duplicate(combined_text, existing_texts)
        is_duplicate: bool = dup_result.get("is_duplicate", False)
        duplicate_probability: float = float(dup_result.get("score", 0.0))
        duplicate_obj = None
        if is_duplicate and dup_result.get("index") is not None:
            matched = existing_complaints[dup_result["index"]]
            duplicate_obj = Complaint.objects.filter(id=matched["id"]).first()

        # ── Step 2b: Image Validation (Adya's stub) ───────────────────────────
        image_label = ""
        if image:
            # Save temporarily to get a filesystem path for validator.
            temp_path = ""
            if hasattr(image, "temporary_file_path"):
                temp_path = image.temporary_file_path()
            else:
                suffix = os.path.splitext(image.name or "")[1] or ".jpg"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    for chunk in image.chunks():
                        tmp.write(chunk)
                    temp_path = tmp.name
            img_result = validate_image(temp_path)
            image_label = img_result.get("label", "")
            if not img_result.get("valid", True):
                logger.warning("Image validation failed: %s", img_result.get("message"))
                # We don't block submission — just record the label
            if temp_path and os.path.exists(temp_path) and not hasattr(image, "temporary_file_path"):
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass

        # ── Step 3: Classify ──────────────────────────────────────────────────
        cls_out = classify_with_confidence(combined_text)
        category = cls_out.get("category", "Other")
        ai_confidence: float = float(cls_out.get("confidence", 0.0))
        logger.info("Complaint classified as: %s (conf=%.3f)", category, ai_confidence)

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
            ai_confidence=ai_confidence,
            duplicate_probability=duplicate_probability,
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
            ComplaintDetailSerializer(complaint, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


# ── GET /api/complaints/ ──────────────────────────────────────────────────────
class ComplaintListView(APIView):
   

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
        serializer = ComplaintListSerializer(
            page, many=True, context={"request": request}
        )
        return paginator.get_paginated_response(serializer.data)


class ComplaintStatsView(APIView):
  

    def get(self, request: Request) -> Response:
        qs = Complaint.objects.all()
        total = qs.count()
        resolved = qs.filter(status=Complaint.Status.RESOLVED).count()
        in_progress = qs.filter(status=Complaint.Status.IN_PROGRESS).count()
        duplicates = qs.filter(is_duplicate=True).count()
        rate = round((resolved / total) * 100) if total else 0
        return Response(
            {
                "total": total,
                "resolved": resolved,
                "in_progress": in_progress,
                "duplicates": duplicates,
                "resolution_rate_percent": rate,
            },
            status=status.HTTP_200_OK,
        )


# ── GET /api/complaint/<id>/ ──────────────────────────────────────────────────
class ComplaintDetailView(APIView):
    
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
            ComplaintDetailSerializer(complaint, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


# ── PATCH /api/complaint/<id>/status/ ─────────────────────────────────────────
class ComplaintStatusUpdateView(APIView):
   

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


class DuplicateCheckView(APIView):
 

    def post(self, request: Request) -> Response:
        text = (request.data.get("text") or "").strip()
        if not text:
            return Response({"error": "text is required"}, status=status.HTTP_400_BAD_REQUEST)

        existing_complaints = list(Complaint.objects.values("id", "title", "description"))
        existing_texts = [f"{row['title']}. {row['description']}" for row in existing_complaints]
        result = check_duplicate(text, existing_texts)

        duplicate_of = None
        if result.get("is_duplicate") and result.get("index") is not None:
            duplicate_of = str(existing_complaints[result["index"]]["id"])

        dup_score = float(result.get("score", 0.0))
        return Response(
            {
                "is_duplicate": bool(result.get("is_duplicate", False)),
                "duplicate_of": duplicate_of,
                "score": dup_score,
                "duplicate_probability": dup_score,
            },
            status=status.HTTP_200_OK,
        )


class ImageValidationView(APIView):
    
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request: Request) -> Response:
        image = request.FILES.get("image")
        if not image:
            return Response({"error": "image is required"}, status=status.HTTP_400_BAD_REQUEST)

        temp_path = ""
        if hasattr(image, "temporary_file_path"):
            temp_path = image.temporary_file_path()
        else:
            suffix = os.path.splitext(image.name or "")[1] or ".jpg"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                for chunk in image.chunks():
                    tmp.write(chunk)
                temp_path = tmp.name

        result = validate_image(temp_path)

        if temp_path and os.path.exists(temp_path) and not hasattr(image, "temporary_file_path"):
            try:
                os.unlink(temp_path)
            except OSError:
                pass

        return Response(result, status=status.HTTP_200_OK)


class ChatbotView(APIView):
    

    def post(self, request: Request) -> Response:
        query = (request.data.get("query") or "").strip()
        if not query:
            return Response({"error": "query is required"}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"response": chatbot_response(query)}, status=status.HTTP_200_OK)
