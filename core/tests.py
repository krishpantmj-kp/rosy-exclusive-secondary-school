from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from academics.models import AdmissionEnquiry
from core.models import AuditLog, CommunityMetric, ContactMessage, SchoolSettings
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
        self.assertRedirects(self.client.get(reverse("events")), reverse("notices"))

    def test_calendar_is_removed_from_public_site(self):
        home = self.client.get(reverse("home"))
        for label in ("Calendar", "Upcoming Events", "View Events"):
            self.assertNotContains(home, label)

        navigation = self.client.get(reverse("facilities"))
        self.assertNotContains(navigation, ">Events</a>")
        gallery = self.client.get(reverse("gallery"))
        self.assertNotContains(gallery, "Upcoming Events")

    def test_pwa_manifest_and_install_entrypoint(self):
        response = self.client.get(reverse("manifest_json"))
        self.assertEqual(response["Content-Type"], "application/manifest+json")
        manifest = response.json()
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["scope"], "/")
        self.assertEqual(manifest["orientation"], "any")
        self.assertEqual(len(manifest["icons"]), 2)
        self.assertTrue(all(icon["src"].endswith(".png") for icon in manifest["icons"]))

        home = self.client.get(reverse("home"))
        self.assertContains(home, 'id="installAppBtn"')
        self.assertContains(home, 'id="installHelpDialog"')
        self.assertContains(home, 'name="apple-mobile-web-app-capable" content="yes"')

    def test_site_content_is_editable_from_admin(self):
        admin_user = User.objects.create_superuser(
            username="site-admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        for route in (
            "admin:core_schoolsettings_changelist",
            "admin:core_communitymetric_changelist",
            "admin:core_communitydistribution_changelist",
            "admin:core_facilitygroup_changelist",
            "admin:core_extracurricularactivity_changelist",
            "admin:academics_facility_changelist",
        ):
            response = self.client.get(reverse(route))
            self.assertEqual(response.status_code, 200, f"Admin page unavailable: {route}")

        metric = CommunityMetric.objects.get(label="Total Students")
        response = self.client.post(
            reverse("admin:core_communitymetric_change", args=(metric.pk,)),
            {
                "label": metric.label,
                "value": "659",
                "order": metric.order,
                "is_published": "on",
                "_save": "Save",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse("home")), "659")

    def test_school_community_facilities_and_activities_are_published(self):
        home = self.client.get(reverse("home"))
        for detail in ("658", "33", "15", "12", "485 (73.7%)", "173 (26.3%)", "Male Teachers", "Female Teachers"):
            self.assertContains(home, detail)

        facilities = self.client.get(reverse("facilities"))
        for facility in (
            "Well-equipped Science Laboratory",
            "Computer Laboratory",
            "Library",
            "Projector Facilities",
            "Safe Drinking Water Facility",
            "Clean and Hygienic Toilets",
            "School Bus / Transportation",
            "Playground",
            "Outdoor Sports Facilities",
            "First Aid and Health Care",
            "CCTV Surveillance",
            "Internet and Wi-Fi Facilities",
            "Extracurricular Activities (ECA) and Co-Curricular Activities (CCA)",
            "School Canteen",
            "Hostel Facility",
            "Student Counselling Facility",
        ):
            self.assertContains(facilities, facility)
        self.assertContains(facilities, "Deusi-Bhailo and Festival Celebrations")
        content = facilities.content.decode()
        self.assertEqual(content.count('class="facility-group-card reveal'), 3)
        self.assertEqual(content.count('class="reveal-scale stagger-'), 16)
        self.assertEqual(content.count('class="activity-card reveal'), 10)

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

    def test_contact_map_uses_school_plus_code_and_allowed_frame_origin(self):
        response = self.client.get(reverse("contact"))
        self.assertContains(
            response,
            "https://maps.google.com/maps?q=VCF6%2B629%2C%20Krishnapur%2C%20Sudurpashchim%20Province%2010400",
        )
        self.assertIn(
            "frame-src 'self' https://maps.google.com https://www.google.com;",
            response.headers["Content-Security-Policy"],
        )

    def test_homepage_shows_school_milestone_without_award_entries(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Milestones &amp; Achievements")
        self.assertContains(response, "Rooted in Krishnapur")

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
