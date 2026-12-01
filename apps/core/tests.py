from django.test import TestCase
from django.urls import reverse

from apps.core.models import EmergencyResource


class HelpPageVerificationTests(TestCase):
    def test_only_verified_published_emergency_resources_are_public(self):
        EmergencyResource.objects.create(
            title="Rujukan belum diverifikasi",
            description="Data internal yang belum boleh dipublikasikan.",
            is_published=True,
            verified_at=None,
        )
        EmergencyResource.objects.create(
            title="Rujukan resmi terverifikasi",
            description="Informasi resmi yang sudah diverifikasi.",
            is_published=True,
            verified_at="2026-12-01",
        )

        response = self.client.get(reverse("core:help"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rujukan resmi terverifikasi")
        self.assertNotContains(response, "Rujukan belum diverifikasi")


class PageStatPrivacyTests(TestCase):
    def test_page_stat_schema_contains_only_aggregate_page_counts(self):
        from apps.core.models import PageStat

        field_names = {field.name for field in PageStat._meta.get_fields()}
        self.assertIn("date", field_names)
        self.assertIn("page_slug", field_names)
        self.assertIn("views", field_names)
        self.assertNotIn("ip_address", field_names)
        self.assertNotIn("user_agent", field_names)
        self.assertNotIn("user", field_names)


class RailwayHealthCheckTests(TestCase):
    def test_health_endpoint_returns_generic_ok_response(self):
        response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
