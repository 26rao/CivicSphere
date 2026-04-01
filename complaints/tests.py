from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from complaints.models import Complaint

class ComplaintAPITestCase(APITestCase):
    def setUp(self):
        # Create a sample complaint directly
        self.complaint = Complaint.objects.create(
            title="Sample test complaint",
            description="This is a test description for a complaint.",
            category="Other",
            technician_type="General Maintenance",
            technician_name="Kiran Patel",
            work_order="Test work order output",
            status=Complaint.Status.OPEN
        )
        
        self.list_url = reverse("list-complaints")
        self.submit_url = reverse("submit-complaint")
        self.detail_url = reverse("detail-complaint", kwargs={"complaint_id": str(self.complaint.id)})
        self.status_update_url = reverse("update-status", kwargs={"complaint_id": str(self.complaint.id)})
        self.duplicate_url = reverse("validate-duplicate")
        self.chatbot_url = reverse("chatbot")
        self.stats_url = reverse("complaint-stats")

    def test_list_complaints(self):
        # Test GET /api/complaints/
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Verify pagination structure
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["title"], "Sample test complaint")

    def test_submit_complaint(self):
        # Test POST /api/complaint/ with Water related text
        data = {
            "title": "Water pipe broken",
            "description": "The water pipe is broken near block 4 and is leaking heavily."
        }
        response = self.client.post(self.submit_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["category"], "Water")
        self.assertEqual(response.data["technician_name"], "Rajesh Kumar")
        self.assertEqual(response.data["status"], "OPEN")
        # Ensure it's not a duplicate by default (due to stubs)
        self.assertFalse(response.data["is_duplicate"])
        self.assertIn("ai_confidence", response.data)
        self.assertIn("duplicate_probability", response.data)
        self.assertGreaterEqual(response.data["ai_confidence"], 0.0)
        self.assertLessEqual(response.data["ai_confidence"], 1.0)
        
    def test_submit_complaint_invalid(self):
        # Test POST /api/complaint/ with invalid data
        data = {
            "title": "wa",
            "description": "short"
        }
        response = self.client.post(self.submit_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data["errors"])
        self.assertIn("description", response.data["errors"])

    def test_get_complaint_detail(self):
        # Test GET /api/complaint/<id>/
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.complaint.id))
        self.assertEqual(response.data["title"], "Sample test complaint")

    def test_update_complaint_status(self):
        # Test PATCH /api/complaint/<id>/status/
        data = {"status": "IN_PROGRESS"}
        response = self.client.patch(self.status_update_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "IN_PROGRESS")
        
        # Verify in DB
        self.complaint.refresh_from_db()
        self.assertEqual(self.complaint.status, "IN_PROGRESS")

    def test_filter_complaints_by_category(self):
        # Test GET /api/complaints/?category=Water
        # First add another record
        Complaint.objects.create(
            title="Garbage nearby",
            description="Garbage thrown near my house.",
            category="Garbage"
        )
        response = self.client.get(self.list_url + "?category=Garbage")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["category"], "Garbage")

    def test_duplicate_validation_endpoint(self):
        response = self.client.post(
            self.duplicate_url,
            {"text": "Sample test complaint. This is a test description for a complaint."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("is_duplicate", response.data)
        self.assertIn("score", response.data)
        self.assertIn("duplicate_probability", response.data)

    def test_chatbot_endpoint(self):
        response = self.client.post(self.chatbot_url, {"query": "How to file complaint?"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("response", response.data)

    def test_complaint_stats_endpoint(self):
        response = self.client.get(self.stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for key in ("total", "resolved", "in_progress", "duplicates", "resolution_rate_percent"):
            self.assertIn(key, response.data)
