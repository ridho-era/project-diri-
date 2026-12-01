from django.conf import settings
from django.contrib import admin
from django.db.models.deletion import ProtectedError
from django.db import connection
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from django.urls import reverse
from cryptography.fernet import Fernet

from apps.accounts.models import User
from apps.core.models import AuditLog, SiteSetting
from apps.feedback.models import FeedbackAnswer, FeedbackSession
from apps.reflection.models import HelpRequest, JournalEntry
from apps.school.models import SchoolClass, StudentProfile


TEST_FERNET_KEY = Fernet.generate_key().decode("ascii")


@override_settings(FIELD_ENCRYPTION_KEY=TEST_FERNET_KEY)
class DIRIPlusAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Semua fixture siswa harus menyetujui versi persetujuan situs yang
        # aktif agar tes benar-benar menjalankan view yang sedang diuji,
        # bukan berhenti pada redirect persetujuan ulang.
        setting = SiteSetting.get_solo()
        cls.consent_version = setting.consent_version

        cls.teacher = User.objects.create_user(
            username="guru_satu",
            password="TeacherPass!4829",
            role=User.ROLE_COUNSELOR,
        )
        cls.other_teacher = User.objects.create_user(
            username="guru_dua",
            password="TeacherPass!4829",
            role=User.ROLE_COUNSELOR,
        )
        cls.admin_user = User.objects.create_user(
            username="admin_panel",
            password="AdminPass!4829",
            role=User.ROLE_ADMIN,
        )
        cls.student_a = User.objects.create_user(
            username="siswa_a",
            password="StudentPass!4829",
            role=User.ROLE_STUDENT,
        )
        cls.student_b = User.objects.create_user(
            username="siswa_b",
            password="StudentPass!4829",
            role=User.ROLE_STUDENT,
        )
        cls.class_a = SchoolClass.objects.create(
            name="X-A", school_year="2026/2027", owner=cls.teacher
        )
        cls.class_b = SchoolClass.objects.create(
            name="X-B", school_year="2026/2027", owner=cls.other_teacher
        )
        StudentProfile.objects.create(
            user=cls.student_a,
            school_class=cls.class_a,
            consent_at=timezone.now(),
            consent_version=cls.consent_version,
        )
        StudentProfile.objects.create(
            user=cls.student_b,
            school_class=cls.class_b,
            consent_at=timezone.now(),
            consent_version=cls.consent_version,
        )

    def setUp(self):
        self.client = Client()

    def test_teacher_profile_uses_teacher_dashboard_layout(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "guru/profile.html")
        self.assertContains(response, 'class="teacher-layout"')
        self.assertContains(response, "Profil Guru BK")
        self.assertContains(response, "Data siswa")
        self.assertNotContains(response, "Navigasi utama")

    def test_teacher_password_change_uses_teacher_dashboard_layout(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("accounts:password_change"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "guru/password_change.html")
        self.assertContains(response, 'class="teacher-layout"')
        self.assertContains(response, "Ganti password")

    def test_admin_dashboard_uses_admin_role_layout(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse("dashboard:admin_home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "admin_panel/base.html")
        self.assertContains(response, 'class="role-layout"')
        self.assertContains(response, "Panel Administrasi")
        self.assertContains(response, "Akun Siswa")
        self.assertNotContains(response, 'aria-label="Navigasi utama"')

    def test_admin_profile_and_password_use_admin_dashboard_layout(self):
        self.client.force_login(self.admin_user)
        profile = self.client.get(reverse("accounts:profile"))
        self.assertEqual(profile.status_code, 200)
        self.assertTemplateUsed(profile, "admin_panel/profile.html")
        self.assertContains(profile, "Panel Administrasi")
        password = self.client.get(reverse("accounts:password_change"))
        self.assertEqual(password.status_code, 200)
        self.assertTemplateUsed(password, "admin_panel/password_change.html")
        self.assertContains(password, "Panel Administrasi")

    def test_student_dashboard_uses_student_role_layout(self):
        self.client.force_login(self.student_a)
        response = self.client.get(reverse("dashboard:student_home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "siswa/base.html")
        self.assertContains(response, 'class="role-layout"')
        self.assertContains(response, "Ruang pribadimu")
        self.assertContains(response, "Jurnal saya")
        self.assertNotContains(response, "Kenali Emosi")
        self.assertNotContains(response, 'aria-label="Navigasi utama"')

    def test_student_profile_and_password_use_student_dashboard_layout(self):
        self.client.force_login(self.student_a)
        profile = self.client.get(reverse("dashboard:student_profile"))
        self.assertEqual(profile.status_code, 200)
        self.assertTemplateUsed(profile, "siswa/profile.html")
        self.assertContains(profile, "Profil saya")
        password = self.client.get(reverse("accounts:password_change"))
        self.assertEqual(password.status_code, 200)
        self.assertTemplateUsed(password, "siswa/password_change.html")
        self.assertContains(password, "Ruang pribadimu")

    def test_student_public_site_link_stays_in_current_tab(self):
        self.client.force_login(self.student_a)
        response = self.client.get(reverse("dashboard:student_home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="role-public-link"')
        self.assertNotContains(response, 'target="_blank"')

    def test_teacher_public_site_link_stays_in_current_tab(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("dashboard:teacher_home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="teacher-sidebar-public-link"')
        self.assertNotContains(response, 'target="_blank"')

    def test_authenticated_public_home_uses_compact_activity_dropdown(self):
        self.client.force_login(self.student_a)
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="navbar navbar-expand-xl site-navbar"')
        self.assertContains(response, 'id="publicActivitiesMenu"')
        self.assertContains(response, "Kartu Situasi")
        self.assertContains(response, "Strategi Menghadapi Situasi")
        self.assertContains(response, "Buka dashboard")

    def test_admin_content_management_uses_admin_dashboard_layout(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse("dashboard:admin_content_list", args=["emosi"]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "admin_panel/content_list.html")
        self.assertContains(response, "Panel Administrasi")

    def test_student_cannot_read_or_modify_another_students_journal(self):
        entry = JournalEntry.objects.create(
            student=self.student_b,
            situation="Situasi milik siswa B",
            note="Catatan rahasia siswa B",
        )
        self.client.force_login(self.student_a)

        self.assertEqual(
            self.client.get(reverse("dashboard:journal_detail", args=[entry.pk])).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(reverse("dashboard:journal_update", args=[entry.pk])).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(reverse("dashboard:journal_delete", args=[entry.pk])).status_code,
            404,
        )
        self.assertTrue(JournalEntry.objects.filter(pk=entry.pk).exists())

    def test_teacher_can_only_read_shared_journal_from_owned_class(self):
        private_entry = JournalEntry.objects.create(
            student=self.student_a,
            note="Belum dibagikan",
        )
        other_class_entry = JournalEntry.objects.create(
            student=self.student_b,
            note="Entri kelas lain",
            shared_with_teacher=True,
        )
        self.client.force_login(self.teacher)
        self.assertEqual(
            self.client.get(reverse("dashboard:teacher_shared_journal_detail", args=[private_entry.pk])).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(reverse("dashboard:teacher_shared_journal_detail", args=[other_class_entry.pk])).status_code,
            404,
        )
        self.assertEqual(self.client.get(reverse("dashboard:teacher_shared_journal_list")).status_code, 200)

    def test_shared_journal_disappears_after_student_revokes_share(self):
        entry = JournalEntry.objects.create(
            student=self.student_a,
            note="Catatan yang sempat dibagikan",
            shared_with_teacher=True,
        )
        self.client.force_login(self.teacher)
        self.assertEqual(
            self.client.get(reverse("dashboard:teacher_shared_journal_detail", args=[entry.pk])).status_code,
            200,
        )
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse("dashboard:journal_share", args=[entry.pk]),
            {"shared": "0"},
        )
        self.assertEqual(response.status_code, 302)
        entry.refresh_from_db()
        self.assertFalse(entry.shared_with_teacher)
        self.client.force_login(self.teacher)
        self.assertEqual(
            self.client.get(reverse("dashboard:teacher_shared_journal_detail", args=[entry.pk])).status_code,
            404,
        )

    def test_admin_dashboard_never_displays_journal_or_teacher_note(self):
        HelpRequest.objects.create(
            student=self.student_a,
            message="Pesan yang hanya boleh dibaca Guru BK",
            teacher_note="Catatan tindak lanjut internal",
        )
        JournalEntry.objects.create(
            student=self.student_a,
            note="Isi jurnal rahasia",
        )
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse("dashboard:admin_home"))
        self.assertEqual(response.status_code, 200)
        body = response.content.decode("utf-8")
        self.assertNotIn("Pesan yang hanya boleh dibaca Guru BK", body)
        self.assertNotIn("Catatan tindak lanjut internal", body)
        self.assertNotIn("Isi jurnal rahasia", body)

    def test_custom_superuser_creation_does_not_require_email(self):
        account = User.objects.create_superuser(
            username="admin_tanpa_email",
            password="UniqueSuperuser!48291",
        )
        self.assertTrue(account.is_superuser)
        self.assertTrue(account.is_staff)
        self.assertEqual(account.role, User.ROLE_ADMIN)
        self.assertEqual(User.REQUIRED_FIELDS, [])

    def test_user_schema_does_not_include_full_name_or_email_fields(self):
        field_names = {field.name for field in User._meta.get_fields()}
        self.assertNotIn("first_name", field_names)
        self.assertNotIn("last_name", field_names)
        self.assertNotIn("email", field_names)

    def test_journal_and_help_request_are_not_registered_in_django_admin(self):
        self.assertNotIn(JournalEntry, admin.site._registry)
        self.assertNotIn(HelpRequest, admin.site._registry)

    def test_non_student_cannot_open_student_dashboard(self):
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(reverse("dashboard:student_home")).status_code, 404)
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reverse("dashboard:student_home")).status_code, 404)

    def test_student_self_registration_is_closed(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pendaftaran mandiri siswa tidak tersedia")
        self.assertNotContains(response, "<input", html=False)

        response = self.client.post(
            reverse("accounts:register"),
            {"alias": "siswa_baru", "password1": "LongUniquePass!48291"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="siswa_baru").exists())

    def test_guest_navigation_has_no_self_registration_link(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, reverse("accounts:register"))
        self.assertNotContains(response, ">Daftar<", html=False)

    def test_login_page_uses_standalone_auth_layout(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ruang akun DIRI+")
        self.assertNotContains(response, "Navigasi utama")
        self.assertNotContains(response, "hero-section")
        self.assertNotContains(response, ">Daftar<", html=False)

    def test_admin_can_create_student_with_pending_consent(self):
        self.client.force_login(self.admin_user)
        response = self.client.post(
            reverse("dashboard:admin_student_new"),
            {"username": "siswa_dibuat_admin", "school_class": self.class_a.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Password sementara")
        student = User.objects.get(username="siswa_dibuat_admin")
        self.assertEqual(student.role, User.ROLE_STUDENT)
        self.assertTrue(student.must_change_password)
        profile = StudentProfile.objects.get(user=student)
        self.assertEqual(profile.school_class, self.class_a)
        self.assertIsNone(profile.consent_at)
        self.assertEqual(profile.consent_version, "")

    def test_student_is_sent_to_consent_page_before_student_area(self):
        profile = StudentProfile.objects.get(user=self.student_a)
        profile.consent_at = None
        profile.consent_version = ""
        profile.save(update_fields=["consent_at", "consent_version"])
        self.client.force_login(self.student_a)
        response = self.client.get(reverse("dashboard:student_home"))
        self.assertRedirects(response, reverse("accounts:consent"), fetch_redirect_response=False)

    def test_student_consent_is_recorded_by_student_action(self):
        profile = StudentProfile.objects.get(user=self.student_a)
        profile.consent_at = None
        profile.consent_version = ""
        profile.save(update_fields=["consent_at", "consent_version"])
        self.client.force_login(self.student_a)
        response = self.client.post(reverse("accounts:consent"), {"consent": "yes"})
        self.assertEqual(response.status_code, 302)
        profile.refresh_from_db()
        self.assertIsNotNone(profile.consent_at)
        self.assertEqual(profile.consent_version, SiteSetting.get_solo().consent_version)

    def test_journal_is_private_by_default(self):
        entry = JournalEntry.objects.create(student=self.student_a, note="Catatan pribadi")
        self.assertFalse(entry.shared_with_teacher)
        self.assertIsNone(entry.shared_at)

    def test_school_class_is_protected_while_student_profile_exists(self):
        with self.assertRaises(ProtectedError):
            self.class_a.delete()

    def test_journal_note_and_teacher_note_are_encrypted_in_database(self):
        journal = JournalEntry.objects.create(
            student=self.student_a,
            note="kalimat pribadi yang tidak boleh terbaca",
        )
        help_request = HelpRequest.objects.create(
            student=self.student_a,
            teacher_note="catatan rahasia guru",
        )
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT note FROM {JournalEntry._meta.db_table} WHERE id = %s",
                [journal.pk],
            )
            journal_ciphertext = cursor.fetchone()[0]
            cursor.execute(
                f"SELECT teacher_note FROM {HelpRequest._meta.db_table} WHERE id = %s",
                [help_request.pk],
            )
            teacher_ciphertext = cursor.fetchone()[0]
        self.assertTrue(journal_ciphertext.startswith("fernet$"))
        self.assertTrue(teacher_ciphertext.startswith("fernet$"))
        self.assertNotIn("kalimat pribadi", journal_ciphertext)
        self.assertNotIn("catatan rahasia", teacher_ciphertext)

    def test_deleting_student_account_cascades_profile_journals_and_help_requests(self):
        JournalEntry.objects.create(student=self.student_a, note="akan dihapus")
        HelpRequest.objects.create(student=self.student_a, message="akan dihapus")
        self.client.force_login(self.student_a)
        response = self.client.post(
            reverse("dashboard:student_delete_account"),
            {"password": "StudentPass!4829"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(pk=self.student_a.pk).exists())
        self.assertFalse(StudentProfile.objects.filter(user_id=self.student_a.pk).exists())
        self.assertFalse(JournalEntry.objects.filter(student_id=self.student_a.pk).exists())
        self.assertFalse(HelpRequest.objects.filter(student_id=self.student_a.pk).exists())

    def test_help_request_student_update_only_while_new(self):
        item = HelpRequest.objects.create(student=self.student_a, message="Minta waktu berbicara")
        self.client.force_login(self.student_a)
        item.status = HelpRequest.STATUS_READ
        item.save(update_fields=["status", "updated_at"])
        response = self.client.post(
            reverse("dashboard:help_update", args=[item.pk]),
            {"message": "Mengubah sesudah dibaca", "preferred_time": "Besok"},
        )
        self.assertEqual(response.status_code, 302)
        item.refresh_from_db()
        self.assertEqual(item.message, "Minta waktu berbicara")

    def test_teacher_cannot_reset_student_from_another_teachers_class(self):
        self.client.force_login(self.other_teacher)
        response = self.client.get(
            reverse("dashboard:teacher_student_reset_password", args=[self.student_a.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_teacher_summary_uses_only_shared_journals(self):
        from apps.emotions.models import Emotion

        additional_students = []
        for index in range(3):
            student = User.objects.create_user(
                username=f"siswa_tambahan_{index}",
                password="StudentPass!4829",
                role=User.ROLE_STUDENT,
            )
            StudentProfile.objects.create(
                user=student,
                school_class=self.class_a,
                consent_version=self.consent_version,
            )
            additional_students.append(student)

        # Total empat siswa saat ini; tambahkan satu agar ambang agregasi tercapai.
        fifth_student = User.objects.create_user(
            username="siswa_tambahan_3",
            password="StudentPass!4829",
            role=User.ROLE_STUDENT,
        )
        StudentProfile.objects.create(
            user=fifth_student,
            school_class=self.class_a,
            consent_version=self.consent_version,
        )

        emotion = Emotion.objects.create(
            name="Emosi Uji",
            slug="emosi-uji",
            description="Emosi untuk pengujian agregasi.",
            is_published=True,
        )
        JournalEntry.objects.create(student=self.student_a, note="Catatan privat")
        JournalEntry.objects.create(
            student=additional_students[0],
            emotion=emotion,
            shared_with_teacher=True,
            note="Catatan yang dibagikan",
        )

        self.client.force_login(self.teacher)
        response = self.client.get(reverse("dashboard:teacher_summary"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["eligible"])
        self.assertEqual(response.context["total_entries"], 1)
        self.assertEqual(response.context["emotions"].count(), 1)
        self.assertEqual(len(response.context["weekly"]), 1)
        self.assertEqual(response.context["weekly"][0]["total"], 1)

    def test_admin_cannot_read_help_request_detail_route(self):
        item = HelpRequest.objects.create(
            student=self.student_a,
            message="Pesan siswa yang privat",
            teacher_note="Tindak lanjut internal",
        )
        self.client.force_login(self.admin_user)
        self.assertEqual(
            self.client.get(reverse("dashboard:teacher_help_detail", args=[item.pk])).status_code,
            404,
        )

    def test_mode_latihan_template_does_not_render_server_save_form(self):
        response = self.client.get(reverse("reflection:reflection"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "journal-save-form")
        self.assertContains(response, "Jawabanmu tidak tersimpan")


class FeedbackScoringTests(TestCase):
    def test_sus_score_formula(self):
        session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        answer = FeedbackAnswer.objects.create(
            session=session,
            **{f"sus_q{i}": value for i, value in enumerate([5, 1, 5, 1, 5, 1, 5, 1, 5, 1], start=1)},
        )
        self.assertEqual(answer.sus_score, 100.0)
        self.assertEqual(answer.sus_category, "Sangat baik pada uji ini")
