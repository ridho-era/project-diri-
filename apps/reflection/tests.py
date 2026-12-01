from pathlib import Path

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.reflection.models import PauseStep, ReflectionQuestion, Strategy


class PublicReflectionTests(TestCase):
    def test_pause_page_only_shows_published_steps(self):
        PauseStep.objects.create(title="Tarik napas", instruction="Bernapas perlahan.", is_published=True)
        PauseStep.objects.create(title="Langkah draf", instruction="Belum terbit.", is_published=False)

        response = self.client.get(reverse("reflection:pause"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tarik napas")
        self.assertNotContains(response, "Langkah draf")

    def test_strategy_page_only_shows_published_strategies(self):
        Strategy.objects.create(
            name="Jeda aman", slug="jeda-aman-uji", kind=Strategy.TYPE_PAUSE,
            summary="Ambil jeda.", is_published=True,
        )
        Strategy.objects.create(
            name="Strategi draf", slug="strategi-draf-uji", kind=Strategy.TYPE_WRITING,
            summary="Belum terbit.", is_published=False,
        )

        response = self.client.get(reverse("reflection:strategies"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jeda aman")
        self.assertNotContains(response, "Strategi draf")

    def test_reflection_page_groups_only_published_questions(self):
        ReflectionQuestion.objects.create(
            stage=ReflectionQuestion.STAGE_SITUATION,
            text="Apa yang sedang terjadi?",
            is_published=True,
        )
        ReflectionQuestion.objects.create(
            stage=ReflectionQuestion.STAGE_SITUATION,
            text="Pertanyaan draf rahasia",
            is_published=False,
        )

        response = self.client.get(reverse("reflection:reflection"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Apa yang sedang terjadi?")
        self.assertNotContains(response, "Pertanyaan draf rahasia")

    def test_guest_reflection_is_practice_mode_without_server_save_form(self):
        response = self.client.get(reverse("reflection:reflection"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jawabanmu tidak tersimpan")
        self.assertNotContains(response, 'id="journal-save-form"')
        self.assertFalse(response.context["journal_mode"])

    def test_logged_in_student_gets_explicit_opt_in_journal_save_form(self):
        student = User.objects.create_user(
            username="student_reflection_test",
            password="StudentPass!12345",
            role=User.ROLE_STUDENT,
        )
        self.client.force_login(student)
        response = self.client.get(reverse("reflection:reflection"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["journal_mode"])
        self.assertContains(response, 'id="journal-save-form"')
        self.assertContains(response, "Simpan ke jurnal saya")

    def test_reflection_javascript_does_not_use_browser_persistent_storage_or_background_network(self):
        project_root = Path(__file__).resolve().parents[2]
        script = (project_root / "static" / "js" / "reflection.js").read_text(encoding="utf-8")
        forbidden = ("localStorage", "sessionStorage", "XMLHttpRequest", "fetch(", "sendBeacon")
        for api in forbidden:
            self.assertNotIn(api, script)
