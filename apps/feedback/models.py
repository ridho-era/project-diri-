from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone
from django.conf import settings
import secrets


def generate_session_code():
    return "UJI-" + secrets.token_hex(4).upper()


SCORE_VALIDATORS = [
    MinValueValidator(1),
    MaxValueValidator(5),
]

SCORE_CHOICES = [
    (1, "1"),
    (2, "2"),
    (3, "3"),
    (4, "4"),
    (5, "5"),
]


class FeedbackSession(models.Model):
    """
    Sesi pengujian anonim.

    Tidak menyimpan nama atau identitas siswa.
    """

    DEVICE_PHONE = "phone"
    DEVICE_LAPTOP = "laptop"
    DEVICE_PRINTED = "printed"

    DEVICE_CHOICES = [
        (DEVICE_PHONE, "Ponsel"),
        (DEVICE_LAPTOP, "Laptop"),
        (DEVICE_PRINTED, "Cetak"),
    ]

    code = models.CharField(
        max_length=20,
        unique=True,
        default=generate_session_code,
        verbose_name="Kode sesi",
        help_text="Contoh: S01, S02, S03."
    )

    date = models.DateField(
        default=timezone.localdate,
        verbose_name="Tanggal pengujian"
    )

    device = models.CharField(
        max_length=20,
        choices=DEVICE_CHOICES,
        verbose_name="Perangkat",
        default=DEVICE_PHONE,
    )

    observer_note = models.TextField(
        blank=True,
        verbose_name="Catatan pengamat",
        help_text="Jangan masukkan nama atau identitas responden."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Dibuat pada"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Diperbarui pada"
    )

    class Meta:
        ordering = ["-date", "code"]
        verbose_name = "Sesi Pengujian"
        verbose_name_plural = "Sesi Pengujian"

    def __str__(self):
        return self.code


class FeedbackAnswer(models.Model):
    """
    Respons angket kemudahan penggunaan secara anonim.

    Bukan jawaban lembar refleksi pribadi siswa.
    """

    session = models.ForeignKey(
        FeedbackSession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="feedback_answers",
        verbose_name="Sesi pengujian"
    )

    score_reading = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES,
        validators=SCORE_VALIDATORS,
        default=3,
        verbose_name="Skor keterbacaan"
    )

    score_navigation = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES,
        validators=SCORE_VALIDATORS,
        default=3,
        verbose_name="Skor navigasi"
    )

    score_comfort = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES,
        validators=SCORE_VALIDATORS,
        default=3,
        verbose_name="Skor kenyamanan"
    )

    score_access = models.PositiveSmallIntegerField(
        choices=SCORE_CHOICES,
        validators=SCORE_VALIDATORS,
        default=3,
        verbose_name="Skor aksesibilitas"
    )

    liked = models.TextField(
        blank=True,
        verbose_name="Hal yang disukai"
    )

    suggestion = models.TextField(
        blank=True,
        verbose_name="Saran umum"
    )

    sus_q1 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 1")
    sus_q2 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 2")
    sus_q3 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 3")
    sus_q4 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 4")
    sus_q5 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 5")
    sus_q6 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 6")
    sus_q7 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 7")
    sus_q8 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 8")
    sus_q9 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 9")
    sus_q10 = models.PositiveSmallIntegerField(choices=SCORE_CHOICES, validators=SCORE_VALIDATORS, default=3, verbose_name="SUS 10")

    submitted_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Waktu pengisian"
    )

    class Meta:
        ordering = ["-submitted_at"]
        verbose_name = "Jawaban Angket"
        verbose_name_plural = "Jawaban Angket"

    @property
    def sus_score(self):
        """SUS: (jumlah kontribusi item ganjil/genap) × 2,5."""
        values = [getattr(self, f"sus_q{i}") for i in range(1, 11)]
        contribution = sum((value - 1) if index % 2 == 0 else (5 - value) for index, value in enumerate(values))
        return round(contribution * 2.5, 1)

    @property
    def sus_category(self):
        """Kategori praktis proyek untuk membaca target awal SUS, bukan diagnosis."""
        score = self.sus_score
        if score < 50:
            return "Perlu perbaikan utama"
        if score < 68:
            return "Di bawah target awal DIRI+"
        if score <= 80:
            return "Mencapai target awal DIRI+"
        return "Sangat baik pada uji ini"

    def __str__(self):
        return f"Angket #{self.pk or 'baru'}"


class TaskObservation(models.Model):
    """
    Hasil observasi lima tugas pengujian website.
    """

    TASK_CHOICES = [
        (1, "Tugas 1 - Menemukan penjelasan emosi"),
        (2, "Tugas 2 - Membuka kartu situasi"),
        (3, "Tugas 3 - Menyelesaikan langkah refleksi"),
        (4, "Tugas 4 - Menemukan strategi respons"),
        (5, "Tugas 5 - Menemukan kontak Guru BK"),
    ]

    session = models.ForeignKey(
        FeedbackSession,
        on_delete=models.CASCADE,
        related_name="task_observations",
        verbose_name="Sesi pengujian"
    )

    task_number = models.PositiveSmallIntegerField(
        choices=TASK_CHOICES,
        verbose_name="Nomor tugas"
    )

    observer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="task_observations", verbose_name="Pengamat Guru BK")

    completed = models.BooleanField(
        default=False,
        verbose_name="Berhasil diselesaikan"
    )

    needed_help = models.BooleanField(
        default=False,
        verbose_name="Membutuhkan bantuan"
    )

    duration_seconds = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Waktu pengerjaan (detik)"
    )

    obstacle = models.TextField(
        blank=True,
        verbose_name="Kendala"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Dibuat pada"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Diperbarui pada"
    )

    class Meta:
        ordering = ["session", "task_number"]
        verbose_name = "Observasi Tugas"
        verbose_name_plural = "Observasi Tugas"

        constraints = [
            models.UniqueConstraint(
                fields=["session", "task_number"],
                name="unique_session_task_number"
            )
        ]

    def __str__(self):
        return f"{self.session} - Tugas {self.task_number}"