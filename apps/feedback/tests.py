from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.core.models import AuditLog, SiteSetting
from apps.feedback.forms import FeedbackForm, TaskObservationForm
from apps.feedback.models import FeedbackAnswer, FeedbackSession, TaskObservation


class FeedbackFormTests(TestCase):
    def setUp(self):
        self.setting = SiteSetting.get_solo()
        self.setting.feedback_enabled = True
        self.setting.save(update_fields=["feedback_enabled", "updated_at"])

    @staticmethod
    def valid_feedback_data(**overrides):
        data = {
            "device": FeedbackSession.DEVICE_PHONE,
            "score_reading": "4",
            "score_navigation": "4",
            "liked": "Petunjuk mudah dipahami.",
            "suggestion": "Ukuran tombol dapat diperbesar.",
        }
        data.update({f"sus_q{i}": "3" for i in range(1, 11)})
        data.update(overrides)
        return data

    def test_all_ten_sus_questions_are_required(self):
        form = FeedbackForm(data=self.valid_feedback_data(sus_q10=""))
        self.assertFalse(form.is_valid())
        self.assertIn("sus_q10", form.errors)

    def test_sus_answers_are_limited_to_one_through_five(self):
        form = FeedbackForm(data=self.valid_feedback_data(sus_q1="6"))
        self.assertFalse(form.is_valid())
        self.assertIn("sus_q1", form.errors)

    def test_valid_form_saves_anonymous_feedback(self):
        form = FeedbackForm(data=self.valid_feedback_data())
        self.assertTrue(form.is_valid(), form.errors)
        answer = form.save()

        self.assertEqual(FeedbackSession.objects.count(), 1)
        self.assertEqual(FeedbackAnswer.objects.count(), 1)
        self.assertEqual(answer.session.device, FeedbackSession.DEVICE_PHONE)
        self.assertTrue(answer.session.code.startswith("UJI-"))
        self.assertFalse(hasattr(answer, "user"))
        self.assertNotIn("user", {field.name for field in answer._meta.get_fields()})
        self.assertNotIn("ip_address", {field.name for field in answer._meta.get_fields()})
        self.assertNotIn("email", {field.name for field in answer._meta.get_fields()})

    def test_legacy_comfort_and_access_scores_are_not_fabricated_from_other_answers(self):
        form = FeedbackForm(data=self.valid_feedback_data(score_reading="5", score_navigation="2"))
        self.assertTrue(form.is_valid(), form.errors)
        answer = form.save()
        self.assertEqual(answer.score_comfort, 3)
        self.assertEqual(answer.score_access, 3)

    def test_sus_formula_minimum_and_maximum(self):
        minimum = FeedbackAnswer.objects.create(
            **{f"sus_q{i}": (1 if i % 2 else 5) for i in range(1, 11)}
        )
        maximum = FeedbackAnswer.objects.create(
            **{f"sus_q{i}": (5 if i % 2 else 1) for i in range(1, 11)}
        )
        self.assertEqual(minimum.sus_score, 0.0)
        self.assertEqual(maximum.sus_score, 100.0)

    def test_sus_formula_midpoint_example(self):
        answer = FeedbackAnswer.objects.create(
            **{f"sus_q{i}": 3 for i in range(1, 11)}
        )
        self.assertEqual(answer.sus_score, 50.0)


class FeedbackViewTests(TestCase):
    def setUp(self):
        self.setting = SiteSetting.get_solo()
        self.setting.feedback_enabled = False
        self.setting.save(update_fields=["feedback_enabled", "updated_at"])
        self.admin = User.objects.create_user(
            username="admin_feedback_test",
            password="AdminPass!12345",
            role=User.ROLE_ADMIN,
        )
        self.teacher = User.objects.create_user(
            username="guru_feedback_test",
            password="GuruPass!12345",
            role=User.ROLE_COUNSELOR,
        )
        self.other_teacher = User.objects.create_user(
            username="guru_feedback_other",
            password="GuruPass!12345",
            role=User.ROLE_COUNSELOR,
        )
        self.student = User.objects.create_user(
            username="siswa_feedback_test",
            password="SiswaPass!12345",
            role=User.ROLE_STUDENT,
        )

    @staticmethod
    def valid_feedback_data():
        data = {
            "device": FeedbackSession.DEVICE_PHONE,
            "score_reading": "4",
            "score_navigation": "5",
            "liked": "Materi ringkas.",
            "suggestion": "Tidak ada.",
        }
        data.update({f"sus_q{i}": "4" for i in range(1, 11)})
        return data

    def test_feedback_get_and_post_are_disabled_by_default(self):
        url = reverse("feedback:form")
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, self.valid_feedback_data()).status_code, 404)
        self.assertEqual(FeedbackAnswer.objects.count(), 0)
        self.assertEqual(FeedbackSession.objects.count(), 0)

    def test_feedback_form_get_and_post_work_when_enabled(self):
        self.setting.feedback_enabled = True
        self.setting.save(update_fields=["feedback_enabled", "updated_at"])
        url = reverse("feedback:form")

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        for number in range(1, 11):
            self.assertContains(response, f'name="sus_q{number}"')
        self.assertContains(response, "Formulir ini anonim")

        response = self.client.post(url, self.valid_feedback_data())
        self.assertRedirects(response, reverse("feedback:thanks"), fetch_redirect_response=False)
        self.assertEqual(FeedbackAnswer.objects.count(), 1)
        self.assertEqual(FeedbackSession.objects.count(), 1)

    def test_invalid_feedback_submission_is_not_saved(self):
        self.setting.feedback_enabled = True
        self.setting.save(update_fields=["feedback_enabled", "updated_at"])
        payload = self.valid_feedback_data()
        payload["sus_q4"] = ""
        response = self.client.post(reverse("feedback:form"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "sus_q4")
        self.assertEqual(FeedbackAnswer.objects.count(), 0)
        self.assertEqual(FeedbackSession.objects.count(), 0)

    def test_thanks_page_is_hidden_when_feedback_is_disabled(self):
        self.assertEqual(self.client.get(reverse("feedback:thanks")).status_code, 404)

    def test_admin_can_read_and_export_feedback_without_respondent_identity(self):
        session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_LAPTOP)
        answer = FeedbackAnswer.objects.create(
            session=session,
            **{f"sus_q{i}": 4 for i in range(1, 11)},
        )
        self.client.force_login(self.admin)

        response = self.client.get(reverse("dashboard:admin_feedback"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, session.code)
        self.assertContains(response, "SUS")

        export = self.client.get(reverse("dashboard:admin_feedback_export"))
        self.assertEqual(export.status_code, 200)
        self.assertIn("text/csv", export["Content-Type"])
        content = export.content.decode("utf-8-sig")
        for number in range(1, 11):
            self.assertIn(f"SUS {number}", content)
        self.assertIn(str(answer.sus_score), content)
        self.assertNotIn("Nama lengkap", content)
        self.assertNotIn("NISN", content)
        self.assertNotIn("Email", content)

    def test_only_admin_can_read_or_export_feedback(self):
        for user in (self.teacher, self.student):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("dashboard:admin_feedback")).status_code, 404)
            self.assertEqual(self.client.get(reverse("dashboard:admin_feedback_export")).status_code, 404)

    def test_feedback_delete_requires_confirmation_post(self):
        answer = FeedbackAnswer.objects.create(**{f"sus_q{i}": 3 for i in range(1, 11)})
        self.client.force_login(self.admin)
        url = reverse("dashboard:admin_feedback_delete", args=[answer.pk])

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(FeedbackAnswer.objects.filter(pk=answer.pk).exists())

        response = self.client.post(url)
        self.assertRedirects(response, reverse("dashboard:admin_feedback"), fetch_redirect_response=False)
        self.assertFalse(FeedbackAnswer.objects.filter(pk=answer.pk).exists())
        self.assertTrue(AuditLog.objects.filter(action=AuditLog.ACTION_DELETE).exists())


class TaskObservationTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="observer_one",
            password="GuruPass!12345",
            role=User.ROLE_COUNSELOR,
        )
        self.other_teacher = User.objects.create_user(
            username="observer_two",
            password="GuruPass!12345",
            role=User.ROLE_COUNSELOR,
        )
        self.admin = User.objects.create_user(
            username="admin_observation_test",
            password="AdminPass!12345",
            role=User.ROLE_ADMIN,
        )
        self.student = User.objects.create_user(
            username="student_observation_test",
            password="SiswaPass!12345",
            role=User.ROLE_STUDENT,
        )

    def observation_payload(self, task_number, **overrides):
        data = {
            "task_number": str(task_number),
            "completed": "on",
            "needed_help": "",
            "duration_seconds": "45",
            "obstacle": "",
            "session_code": "",
        }
        data.update(overrides)
        return data

    def test_teacher_can_create_and_group_five_observation_tasks(self):
        self.client.force_login(self.teacher)
        url = reverse("feedback:observation_new")

        response = self.client.post(url, self.observation_payload(1))
        self.assertEqual(response.status_code, 302)
        first = TaskObservation.objects.get(observer=self.teacher, task_number=1)
        code = first.session.code

        for task_number in range(2, 6):
            payload = self.observation_payload(task_number, session_code=code)
            response = self.client.post(url, payload)
            self.assertEqual(response.status_code, 302)

        self.assertEqual(TaskObservation.objects.filter(observer=self.teacher).count(), 5)
        self.assertEqual(
            TaskObservation.objects.filter(observer=self.teacher).values("session_id").distinct().count(),
            1,
        )

    def test_teacher_cannot_reuse_another_teachers_session_code(self):
        session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        TaskObservation.objects.create(
            session=session,
            task_number=1,
            observer=self.other_teacher,
        )
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("feedback:observation_new"),
            self.observation_payload(2, session_code=session.code),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kode sesi tidak ditemukan")
        self.assertFalse(TaskObservation.objects.filter(session=session, observer=self.teacher).exists())

    def test_teacher_cannot_record_same_task_twice_in_one_session(self):
        session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        TaskObservation.objects.create(session=session, task_number=1, observer=self.teacher)
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("feedback:observation_new"),
            self.observation_payload(1, session_code=session.code),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tugas ini sudah dicatat")
        self.assertEqual(TaskObservation.objects.filter(session=session).count(), 1)

    def test_teacher_observation_list_is_scoped_to_current_teacher(self):
        own_session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        other_session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_LAPTOP)
        TaskObservation.objects.create(session=own_session, task_number=1, observer=self.teacher)
        TaskObservation.objects.create(session=other_session, task_number=2, observer=self.other_teacher)
        self.client.force_login(self.teacher)

        response = self.client.get(reverse("feedback:observation_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, own_session.code)
        self.assertNotContains(response, other_session.code)

    def test_only_teacher_can_access_observation_tools(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("feedback:observation_list")).status_code, 404)
        self.assertEqual(self.client.get(reverse("feedback:observation_new")).status_code, 404)

    def test_admin_can_read_export_and_delete_observations(self):
        session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        item = TaskObservation.objects.create(
            session=session,
            task_number=1,
            observer=self.teacher,
            completed=True,
            needed_help=False,
            duration_seconds=35,
        )
        self.client.force_login(self.admin)

        response = self.client.get(reverse("dashboard:admin_observations"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, session.code)

        export = self.client.get(reverse("dashboard:admin_observations_export"))
        self.assertEqual(export.status_code, 200)
        content = export.content.decode("utf-8-sig")
        self.assertIn(session.code, content)
        self.assertIn("Durasi detik", content)
        self.assertIn("Catatan kendala", content)

        delete_url = reverse("dashboard:admin_observation_delete", args=[item.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(TaskObservation.objects.filter(pk=item.pk).exists())
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("dashboard:admin_observations"), fetch_redirect_response=False)
        self.assertFalse(TaskObservation.objects.filter(pk=item.pk).exists())

    def test_teacher_and_student_cannot_access_admin_observation_data(self):
        for user in (self.teacher, self.student):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("dashboard:admin_observations")).status_code, 404)
            self.assertEqual(self.client.get(reverse("dashboard:admin_observations_export")).status_code, 404)
