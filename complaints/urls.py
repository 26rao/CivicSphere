from django.urls import path
from .views import (
    SubmitComplaintView,
    ComplaintListView,
    ComplaintStatsView,
    ComplaintDetailView,
    ComplaintStatusUpdateView,
    DuplicateCheckView,
    ImageValidationView,
    ChatbotView,
)

urlpatterns = [
    # Submit a new complaint (full ML pipeline)
    path("complaint/", SubmitComplaintView.as_view(), name="submit-complaint"),
    # Dashboard aggregates (must be before complaints/ list route)
    path("complaints/stats/", ComplaintStatsView.as_view(), name="complaint-stats"),
    # List all complaints (paginated, filterable)
    path("complaints/", ComplaintListView.as_view(), name="list-complaints"),
    # Retrieve single complaint by UUID
    path("complaint/<str:complaint_id>/", ComplaintDetailView.as_view(), name="detail-complaint"),
    # Update status
    path("complaint/<str:complaint_id>/status/", ComplaintStatusUpdateView.as_view(), name="update-status"),
    # Adya validation APIs
    path("validate/duplicate/", DuplicateCheckView.as_view(), name="validate-duplicate"),
    path("validate/image/", ImageValidationView.as_view(), name="validate-image"),
    path("chatbot/", ChatbotView.as_view(), name="chatbot"),
]
