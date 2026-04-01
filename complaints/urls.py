from django.urls import path
from .views import (
    SubmitComplaintView,
    ComplaintListView,
    ComplaintDetailView,
    ComplaintStatusUpdateView,
)

urlpatterns = [
    # Submit a new complaint (full ML pipeline)
    path("complaint/", SubmitComplaintView.as_view(), name="submit-complaint"),
    # List all complaints (paginated, filterable)
    path("complaints/", ComplaintListView.as_view(), name="list-complaints"),
    # Retrieve single complaint by UUID
    path("complaint/<str:complaint_id>/", ComplaintDetailView.as_view(), name="detail-complaint"),
    # Update status
    path("complaint/<str:complaint_id>/status/", ComplaintStatusUpdateView.as_view(), name="update-status"),
]
