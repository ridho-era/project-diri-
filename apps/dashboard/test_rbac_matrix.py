"""Regression matrix for role-based routes and cross-owner data isolation."""

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.core.models import SiteSetting
from apps.reflection.models import HelpRequest, JournalEntry
from apps.school.models import SchoolClass, StudentProfile


class RoleRouteMatrixTests(TestCase):
    """Every role-specific route must reject the other actors with 404."""

    @classmethod
    def setUpTestData(cls):
        setting = SiteSetting.get_solo()
        cls.teacher = User.objects.create_user(
            username="matrix_guru", password="TeacherPass!4829", role=User.ROLE_COUNSELOR
        )
        cls.admin = User.objects.create_user(
            username="matrix_admin", password="AdminPass!4829", role=User.ROLE_ADMIN
        )
        cls.student = User.objects.create_user(
            username="matrix_siswa", password="StudentPass!4829", role=User.ROLE_STUDENT
        )
        cls.school_class = SchoolClass.objects.create(
            name="X-Matrix", school_year="2026/2027", owner=cls.teacher
        )
        StudentProfile.objects.create(
            user=cls.student,
            school_class=cls.school_class,
            consent_at=timezone.now(),
            consent_version=setting.consent_version,
        )

    def setUp(self):
        self.client = Client()
        self.users = {
            User.ROLE_STUDENT: self.student,
            User.ROLE_COUNSELOR: self.teacher,
            User.ROLE_ADMIN: self.admin,
        }

    def test_role_specific_routes_reject_every_unauthorized_actor(self):
        # Routes yang hanya boleh dibuka oleh siswa.
        student_routes = [
            ("dashboard:student_home", {}),
            ("dashboard:journal_list", {}),
            ("dashboard:journal_new", {}),
            ("dashboard:journal_export", {}),
            ("dashboard:journal_detail", {"pk": 999999}),
            ("dashboard:journal_update", {"pk": 999999}),
            ("dashboard:journal_delete", {"pk": 999999}),
            ("dashboard:journal_share", {"pk": 999999}),
            ("dashboard:help_list", {}),
            ("dashboard:help_new", {}),
            ("dashboard:help_update", {"pk": 999999}),
            ("dashboard:help_delete", {"pk": 999999}),
            ("dashboard:student_profile", {}),
            ("dashboard:student_delete_account", {}),
        ]

        # Routes Guru BK; observasi tugas termasuk di namespace feedback.
        teacher_routes = [
            ("dashboard:teacher_home", {}),
            ("dashboard:teacher_class_list", {}),
            ("dashboard:teacher_class_new", {}),
            ("dashboard:teacher_class_update", {"pk": 999999}),
            ("dashboard:teacher_class_delete", {"pk": 999999}),
            ("dashboard:teacher_class_code", {"pk": 999999}),
            ("dashboard:teacher_student_list", {}),
            ("dashboard:teacher_student_status", {"user_id": 999999}),
            ("dashboard:teacher_student_transfer", {"user_id": 999999}),
            ("dashboard:teacher_student_reset_password", {"user_id": 999999}),
            ("dashboard:teacher_student_delete", {"user_id": 999999}),
            ("dashboard:teacher_shared_journal_list", {}),
            ("dashboard:teacher_shared_journal_detail", {"pk": 999999}),
            ("dashboard:teacher_help_list", {}),
            ("dashboard:teacher_help_detail", {"pk": 999999}),
            ("dashboard:teacher_summary", {}),
            ("dashboard:teacher_audit", {}),
            ("feedback:observation_list", {}),
            ("feedback:observation_new", {}),
        ]

        # Route Admin; pengelolaan konten dipisah karena memang boleh oleh Guru BK dan Admin.
        admin_routes = [
            ("dashboard:admin_home", {}),
            ("dashboard:admin_teacher_list", {}),
            ("dashboard:admin_teacher_new", {}),
            ("dashboard:admin_teacher_update", {"user_id": 999999}),
            ("dashboard:admin_teacher_delete", {"user_id": 999999}),
            ("dashboard:admin_student_list", {}),
            ("dashboard:admin_student_new", {}),
            ("dashboard:admin_student_status", {"user_id": 999999}),
            ("dashboard:admin_student_delete", {"user_id": 999999}),
            ("dashboard:admin_class_list", {}),
            ("dashboard:admin_class_update", {"pk": 999999}),
            ("dashboard:admin_class_delete", {"pk": 999999}),
            ("dashboard:admin_settings", {}),
            ("dashboard:admin_audit", {}),
            ("dashboard:admin_audit_export", {}),
            ("dashboard:admin_feedback", {}),
            ("dashboard:admin_feedback_export", {}),
            ("dashboard:admin_feedback_delete", {"pk": 999999}),
            ("dashboard:admin_observations", {}),
            ("dashboard:admin_observations_export", {}),
            ("dashboard:admin_observation_delete", {"pk": 999999}),
            ("dashboard:admin_run_retention", {}),
        ]

        for route_group, allowed_roles in (
            (student_routes, {User.ROLE_STUDENT}),
            (teacher_routes, {User.ROLE_COUNSELOR}),
            (admin_routes, {User.ROLE_ADMIN}),
        ):
            for route_name, kwargs in route_group:
                for role, user in self.users.items():
                    if role in allowed_roles:
                        continue
                    with self.subTest(route=route_name, unauthorized_role=role):
                        self.client.force_login(user)
                        response = self.client.get(reverse(route_name, kwargs=kwargs))
                        self.assertEqual(response.status_code, 404)

    def test_shared_content_management_routes_allow_teacher_and_admin_only(self):
        shared_routes = [
            ("dashboard:content_list", {"kind": "emosi"}),
            ("dashboard:content_new", {"kind": "emosi"}),
            ("dashboard:content_update", {"kind": "emosi", "pk": 999999}),
            ("dashboard:content_delete", {"kind": "emosi", "pk": 999999}),
            ("dashboard:content_archive", {"kind": "emosi", "pk": 999999}),
        ]
        self.client.force_login(self.student)
        for route_name, kwargs in shared_routes:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name, kwargs=kwargs))
                self.assertEqual(response.status_code, 404)

        for user in (self.teacher, self.admin):
            self.client.force_login(user)
            response = self.client.get(
                reverse("dashboard:content_list", kwargs={"kind": "emosi"})
            )
            self.assertEqual(response.status_code, 200)


class CrossOwnerIsolationMatrixTests(TestCase):
    """A teacher/student cannot access another owner's records by changing IDs."""

    @classmethod
    def setUpTestData(cls):
        setting = SiteSetting.get_solo()
        cls.teacher_a = User.objects.create_user(
            username="matrix_guru_a", password="TeacherPass!4829", role=User.ROLE_COUNSELOR
        )
        cls.teacher_b = User.objects.create_user(
            username="matrix_guru_b", password="TeacherPass!4829", role=User.ROLE_COUNSELOR
        )
        cls.student_a = User.objects.create_user(
            username="matrix_siswa_a", password="StudentPass!4829", role=User.ROLE_STUDENT
        )
        cls.student_b = User.objects.create_user(
            username="matrix_siswa_b", password="StudentPass!4829", role=User.ROLE_STUDENT
        )
        cls.class_a = SchoolClass.objects.create(
            name="X-A-Matrix", school_year="2026/2027", owner=cls.teacher_a
        )
        cls.class_b = SchoolClass.objects.create(
            name="X-B-Matrix", school_year="2026/2027", owner=cls.teacher_b
        )
        for student, school_class in (
            (cls.student_a, cls.class_a),
            (cls.student_b, cls.class_b),
        ):
            StudentProfile.objects.create(
                user=student,
                school_class=school_class,
                consent_at=timezone.now(),
                consent_version=setting.consent_version,
            )

    def setUp(self):
        self.client = Client()

    def test_teacher_cannot_access_other_teachers_class_student_journal_or_help(self):
        foreign_journal = JournalEntry.objects.create(
            student=self.student_b, note="Jurnal kelas Guru BK B", shared_with_teacher=True
        )
        foreign_help = HelpRequest.objects.create(
            student=self.student_b, message="Pesan bantuan siswa B"
        )
        self.client.force_login(self.teacher_a)

        requests = [
            ("dashboard:teacher_class_update", {"pk": self.class_b.pk}, "GET"),
            ("dashboard:teacher_class_delete", {"pk": self.class_b.pk}, "GET"),
            ("dashboard:teacher_class_code", {"pk": self.class_b.pk}, "POST"),
            ("dashboard:teacher_student_status", {"user_id": self.student_b.pk}, "POST"),
            ("dashboard:teacher_student_transfer", {"user_id": self.student_b.pk}, "POST"),
            ("dashboard:teacher_student_reset_password", {"user_id": self.student_b.pk}, "GET"),
            ("dashboard:teacher_student_delete", {"user_id": self.student_b.pk}, "GET"),
            ("dashboard:teacher_shared_journal_detail", {"pk": foreign_journal.pk}, "GET"),
            ("dashboard:teacher_help_detail", {"pk": foreign_help.pk}, "GET"),
        ]
        for route_name, kwargs, method in requests:
            with self.subTest(route=route_name, method=method):
                if method == "POST":
                    response = self.client.post(reverse(route_name, kwargs=kwargs), {})
                else:
                    response = self.client.get(reverse(route_name, kwargs=kwargs))
                self.assertEqual(response.status_code, 404)

        self.assertTrue(User.objects.filter(pk=self.student_b.pk).exists())
        self.assertTrue(JournalEntry.objects.filter(pk=foreign_journal.pk).exists())
        self.assertTrue(HelpRequest.objects.filter(pk=foreign_help.pk).exists())
        self.assertTrue(SchoolClass.objects.filter(pk=self.class_b.pk).exists())

    def test_student_cannot_update_delete_or_share_another_students_records(self):
        foreign_journal = JournalEntry.objects.create(
            student=self.student_b, note="Jurnal rahasia siswa B"
        )
        foreign_help = HelpRequest.objects.create(
            student=self.student_b, message="Permintaan siswa B"
        )
        self.client.force_login(self.student_a)

        requests = [
            ("dashboard:journal_detail", {"pk": foreign_journal.pk}, "GET"),
            ("dashboard:journal_update", {"pk": foreign_journal.pk}, "GET"),
            ("dashboard:journal_delete", {"pk": foreign_journal.pk}, "POST"),
            ("dashboard:journal_share", {"pk": foreign_journal.pk}, "POST"),
            ("dashboard:help_update", {"pk": foreign_help.pk}, "GET"),
            ("dashboard:help_delete", {"pk": foreign_help.pk}, "POST"),
        ]
        for route_name, kwargs, method in requests:
            with self.subTest(route=route_name, method=method):
                if method == "POST":
                    response = self.client.post(reverse(route_name, kwargs=kwargs), {"shared": "1"})
                else:
                    response = self.client.get(reverse(route_name, kwargs=kwargs))
                self.assertEqual(response.status_code, 404)

        foreign_journal.refresh_from_db()
        self.assertFalse(foreign_journal.shared_with_teacher)
        self.assertTrue(JournalEntry.objects.filter(pk=foreign_journal.pk).exists())
        self.assertTrue(HelpRequest.objects.filter(pk=foreign_help.pk).exists())
