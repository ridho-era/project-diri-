import secrets

from django.conf import settings
from django.db import models


def generate_join_code(length=8):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


class SchoolClass(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nama kelas")
    school_year = models.CharField(max_length=20, verbose_name="Tahun ajaran")
    join_code = models.CharField(max_length=24, unique=True, default=generate_join_code, verbose_name="Kode gabung")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_school_classes",
        limit_choices_to={"role": "guru_bk"},
        verbose_name="Guru BK pemilik",
    )
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    join_enabled = models.BooleanField(default=True, verbose_name="Kode gabung aktif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["school_year", "name"]
        verbose_name = "Kelas"
        verbose_name_plural = "Kelas"

    def save(self, *args, **kwargs):
        if not self.join_code:
            self.join_code = generate_join_code()
        if self.join_code:
            self.join_code = self.join_code.upper()
        super().save(*args, **kwargs)

    def regenerate_join_code(self):
        for _ in range(20):
            candidate = generate_join_code()
            if not SchoolClass.objects.filter(join_code=candidate).exclude(pk=self.pk).exists():
                self.join_code = candidate
                self.save(update_fields=["join_code", "updated_at"])
                return candidate
        raise RuntimeError("Tidak dapat membuat kode kelas unik. Silakan coba kembali.")

    @property
    def student_count(self):
        return self.student_profiles.filter(user__is_active=True).count()

    def __str__(self):
        return f"{self.name} ({self.school_year})"


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
        limit_choices_to={"role": "siswa"},
        verbose_name="Akun siswa",
    )
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="student_profiles",
        verbose_name="Kelas",
    )
    consent_at = models.DateTimeField(null=True, blank=True, default=None, verbose_name="Waktu persetujuan")
    consent_version = models.CharField(max_length=40, blank=True, default="", verbose_name="Versi persetujuan")

    class Meta:
        verbose_name = "Profil Siswa"
        verbose_name_plural = "Profil Siswa"

    def __str__(self):
        return f"{self.user.username} — {self.school_class}"
