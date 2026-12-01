from django.db import models

from apps.core.models import ContentBaseModel


class PauseStep(ContentBaseModel):
    """
    Langkah panduan jeda sebelum merespons.
    """

    title = models.CharField(
        max_length=150,
        verbose_name="Judul langkah"
    )

    instruction = models.TextField(
        verbose_name="Instruksi"
    )

    duration_seconds = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Durasi dalam detik",
        help_text="Boleh dikosongkan jika tidak membutuhkan durasi."
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Langkah Jeda"
        verbose_name_plural = "Langkah Jeda"

    def __str__(self):
        return self.title


class ReflectionQuestion(ContentBaseModel):
    """
    Pertanyaan panduan untuk lembar refleksi.

    Model ini menyimpan pertanyaan, bukan jawaban siswa.
    """

    STAGE_SITUATION = "situation"
    STAGE_EMOTION = "emotion"
    STAGE_NEED = "need"
    STAGE_RESPONSE = "response"

    STAGE_CHOICES = [
        (STAGE_SITUATION, "Situasi"),
        (STAGE_EMOTION, "Emosi"),
        (STAGE_NEED, "Kebutuhan"),
        (STAGE_RESPONSE, "Respons"),
    ]

    stage = models.CharField(
        max_length=20,
        choices=STAGE_CHOICES,
        verbose_name="Tahap refleksi"
    )

    text = models.TextField(
        verbose_name="Pertanyaan"
    )

    hint = models.TextField(
        blank=True,
        verbose_name="Petunjuk"
    )

    options = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Pilihan contoh",
        help_text=(
            "Berisi pilihan contoh yang disediakan pengelola, "
            "bukan jawaban siswa."
        )
    )

    is_optional = models.BooleanField(
        default=True,
        verbose_name="Boleh dilewati"
    )

    step_no = models.PositiveSmallIntegerField(default=1, verbose_name="Nomor langkah")
    prompt = models.TextField(blank=True, verbose_name="Prompt")
    helper_text = models.TextField(blank=True, verbose_name="Teks bantuan")
    is_skippable = models.BooleanField(default=True, verbose_name="Dapat dilewati")

    @property
    def display_prompt(self):
        return self.prompt or self.text

    @property
    def display_helper_text(self):
        return self.helper_text or self.hint

    class Meta:
        ordering = ["order", "stage"]
        verbose_name = "Pertanyaan Refleksi"
        verbose_name_plural = "Pertanyaan Refleksi"

    def __str__(self):
        return f"{self.get_stage_display()} - {self.text[:60]}"


class Strategy(ContentBaseModel):
    """
    Strategi respons adaptif untuk materi psikoedukasi.
    """

    TYPE_PAUSE = "pause"
    TYPE_BREATHING = "breathing"
    TYPE_WRITING = "writing"
    TYPE_TALKING = "talking"
    TYPE_HELP = "help"

    TYPE_CHOICES = [
        (TYPE_PAUSE, "Mengambil jeda"),
        (TYPE_BREATHING, "Bernapas perlahan"),
        (TYPE_WRITING, "Menulis perasaan"),
        (TYPE_TALKING, "Berbicara dengan orang tepercaya"),
        (TYPE_HELP, "Meminta bantuan"),
    ]

    name = models.CharField(
        max_length=150,
        verbose_name="Nama strategi"
    )

    slug = models.SlugField(
        max_length=170,
        unique=True,
        verbose_name="Slug"
    )

    kind = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name="Jenis strategi"
    )

    summary = models.TextField(
        verbose_name="Ringkasan strategi"
    )

    steps = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Langkah-langkah",
        help_text="Berisi daftar langkah strategi dalam format JSON."
    )

    title = models.CharField(max_length=150, blank=True, verbose_name="Judul")
    description = models.TextField(blank=True, verbose_name="Deskripsi")
    category = models.CharField(max_length=30, blank=True, verbose_name="Kategori")
    safety_note = models.TextField(blank=True, verbose_name="Catatan keselamatan")

    @property
    def display_title(self):
        return self.title or self.name

    @property
    def display_description(self):
        return self.description or self.summary

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Strategi"
        verbose_name_plural = "Strategi"

    def __str__(self):
        return self.name

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from cryptography.fernet import Fernet, InvalidToken
from django.db import models


class EncryptedTextField(models.TextField):
    """TextField yang mengenkripsi nilai dengan Fernet sebelum disimpan."""
    prefix = "fernet$"

    def _fernet(self):
        key = getattr(settings, "FIELD_ENCRYPTION_KEY", "")
        if not key:
            raise ImproperlyConfigured(
                "FIELD_ENCRYPTION_KEY belum diatur. Isi kunci Fernet di .env sebelum menyimpan catatan."
            )
        try:
            return Fernet(key.encode("ascii") if isinstance(key, str) else key)
        except (ValueError, TypeError) as exc:
            raise ImproperlyConfigured("FIELD_ENCRYPTION_KEY bukan kunci Fernet yang valid.") from exc

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value in (None, ""):
            return value
        token = self._fernet().encrypt(str(value).encode("utf-8")).decode("ascii")
        return self.prefix + token

    def from_db_value(self, value, expression, connection):
        if value in (None, ""):
            return value
        if not value.startswith(self.prefix):
            raise ImproperlyConfigured(
                "Ditemukan catatan nonkosong yang tidak terenkripsi. Hentikan akses data dan lakukan audit/migrasi sebelum digunakan."
            )
        token = value[len(self.prefix):]
        try:
            return self._fernet().decrypt(token.encode("ascii")).decode("utf-8")
        except InvalidToken as exc:
            raise ImproperlyConfigured(
                "Catatan tidak dapat didekripsi. Pastikan FIELD_ENCRYPTION_KEY sama dengan kunci saat data dibuat."
            ) from exc


class JournalEntry(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="journal_entries",
        limit_choices_to={"role": "siswa"},
        verbose_name="Siswa",
    )
    entry_date = models.DateField(default=timezone.localdate, verbose_name="Tanggal")
    situation = models.TextField(blank=True, verbose_name="Situasi")
    emotion = models.ForeignKey(
        "emotions.Emotion", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="journal_entries", verbose_name="Emosi",
    )
    intensity = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Intensitas (1–5)",
    )
    need = models.TextField(blank=True, verbose_name="Kebutuhan")
    chosen_strategy = models.ForeignKey(
        Strategy, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="journal_entries", verbose_name="Respons/strategi",
    )
    note = EncryptedTextField(blank=True, default="", verbose_name="Catatan terenkripsi")
    shared_with_teacher = models.BooleanField(default=False, verbose_name="Dibagikan ke Guru BK")
    shared_at = models.DateTimeField(null=True, blank=True, verbose_name="Dibagikan pada")
    teacher_read_at = models.DateTimeField(null=True, blank=True, verbose_name="Dibaca Guru BK pada")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-entry_date", "-created_at"]
        verbose_name = "Jurnal Refleksi"
        verbose_name_plural = "Jurnal Refleksi"
        indexes = [models.Index(fields=["student", "entry_date"], name="refl_journal_student_dt_idx")]

    def __str__(self):
        return f"Jurnal {self.student.username} - {self.entry_date}"


class HelpRequest(models.Model):
    STATUS_NEW = "baru"
    STATUS_READ = "dibaca"
    STATUS_SCHEDULED = "dijadwalkan"
    STATUS_DONE = "selesai"
    STATUS_CHOICES = [
        (STATUS_NEW, "Baru"),
        (STATUS_READ, "Dibaca"),
        (STATUS_SCHEDULED, "Dijadwalkan"),
        (STATUS_DONE, "Selesai"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="help_requests",
        limit_choices_to={"role": "siswa"},
        verbose_name="Siswa",
    )
    message = models.CharField(max_length=500, blank=True, verbose_name="Pesan (opsional)")
    preferred_time = models.CharField(max_length=120, blank=True, verbose_name="Waktu yang diinginkan")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_NEW, db_index=True, verbose_name="Status")
    teacher_note = EncryptedTextField(blank=True, default="", verbose_name="Catatan tindak lanjut terenkripsi")
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="handled_help_requests", limit_choices_to={"role": "guru_bk"},
        verbose_name="Ditangani oleh",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Permintaan Bantuan"
        verbose_name_plural = "Permintaan Bantuan"
        indexes = [models.Index(fields=["student", "status"], name="refl_help_student_status_idx")]

    def __str__(self):
        return f"Permintaan #{self.pk} ({self.get_status_display()})"
