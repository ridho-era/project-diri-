from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User
from apps.core.models import SiteSetting
from apps.school.models import SchoolClass, StudentProfile


class Command(BaseCommand):
    help = "Membuat akun dan kelas dummy secara idempoten untuk pengujian lokal."

    def handle(self, *args, **options):
        with transaction.atomic():
            admin, admin_created = User.objects.get_or_create(
                username="admin_dummy",
                defaults={"role": User.ROLE_ADMIN, "is_staff": True, "is_superuser": True},
            )
            if admin_created:
                admin.set_password("DemoAdmin2026!")
                admin.save()

            teacher, teacher_created = User.objects.get_or_create(
                username="guru_dummy",
                defaults={"role": User.ROLE_COUNSELOR, "is_active": True, "must_change_password": True},
            )
            if teacher_created:
                teacher.set_password("DemoGuru2026!")
                teacher.save()

            school_class, _ = SchoolClass.objects.get_or_create(
                name="X Dummy", school_year="2026/2027", owner=teacher,
                defaults={"is_active": True, "join_enabled": True},
            )

            for username in ("siswa_a_dummy", "siswa_b_dummy"):
                student, created = User.objects.get_or_create(
                    username=username,
                    defaults={"role": User.ROLE_STUDENT, "is_active": True},
                )
                if created:
                    student.set_password("DemoSiswa2026!")
                    student.save()
                StudentProfile.objects.get_or_create(
                    user=student,
                    defaults={"school_class": school_class, "consent_at": None, "consent_version": ""},
                )

            SiteSetting.get_solo()

        self.stdout.write(self.style.SUCCESS("Data dummy tersedia."))
        if admin_created:
            self.stdout.write("Admin dummy baru: admin_dummy / DemoAdmin2026!")
        if teacher_created:
            self.stdout.write("Guru dummy baru: guru_dummy / DemoGuru2026! (wajib ganti password)")
        self.stdout.write("Siswa dummy: siswa_a_dummy dan siswa_b_dummy / DemoSiswa2026!")
        self.stdout.write(f"Kode kelas: {school_class.join_code}")
        self.stdout.write(self.style.WARNING("Hanya gunakan akun ini untuk pengujian lokal, bukan produksi."))
