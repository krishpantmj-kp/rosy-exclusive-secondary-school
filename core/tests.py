from django.contrib.auth.models import Group, User
from django.test import Client, TestCase
from django.urls import reverse

from academics.models import AdmissionEnquiry
from core.models import AuditLog, ContactMessage, SchoolSettings
from notifications.models import PushSubscription


class WebsitePagesAndSecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        SchoolSettings.get_solo()

    def test_all_pages_return_200(self):
        url_names = [
            "home",
            "about",
            "academics",
            "exam_routines",
            "exam_results",
            "faculty",
            "facilities",
            "admissions",
            "events",
            "gallery",
            "notices",
            "achievements",
            "downloads",
            "faq",
            "careers",
            "contact",
            "privacy",
            "terms",
            "offline",
            "manifest_json",
            "service_worker",
            "robots_txt",
        ]
        for name in url_names:
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200, f"Failed on {name}")
            self.assertIn("X-Content-Type-Options", resp.headers)
            self.assertIn("Content-Security-Policy", resp.headers)

    def test_admission_enquiry_submission(self):
        resp = self.client.post(
            reverse("admissions"),
            {
                "student_name": "Aarav Pant",
                "parent_name": "Hari Pant",
                "phone": "9800000000",
                "grade_applying_for": "Grade 8",
                "address": "Krishnapur-04, Kanchanpur",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(AdmissionEnquiry.objects.count(), 1)
        self.assertTrue(AuditLog.objects.filter(model_name="AdmissionEnquiry").exists())

    def test_contact_form_submission(self):
        resp = self.client.post(
            reverse("contact"),
            {
                "name": "Sita Joshi",
                "phone": "9811111111",
                "subject": "Bus Route",
                "message": "Please share bus route details.",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_push_subscribe_and_unsubscribe(self):
        payload = {
            "endpoint": "https://fcm.googleapis.com/fcm/send/test-endpoint-123",
            "keys": {"p256dh": "test-p256dh-key", "auth": "test-auth-key"},
        }
        resp = self.client.post(
            reverse("push_subscribe"),
            data=payload,
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(PushSubscription.objects.filter(is_active=True).exists())

        resp_unsub = self.client.post(
            reverse("push_unsubscribe"),
            data={"endpoint": payload["endpoint"]},
            content_type="application/json",
        )
        self.assertEqual(resp_unsub.status_code, 200)
        self.assertFalse(PushSubscription.objects.get(endpoint=payload["endpoint"]).is_active)
