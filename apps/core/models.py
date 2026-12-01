from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class ContentBaseModel(models.Model):
    """
    Abstract base model untuk seluruh konten DIRI+.
    """

    is_published = models.BooleanField(
        default=False,
        verbose_name="Sudah dipublikasikan",
        help_text="Aktifkan setelah konten diperiksa."
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Urutan tampilan"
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
        abstract = True
        ordering = ["order", "-created_at"]
        verbose_name = "Konten"
        verbose_name_plural = "Konten"

    def __str__(self):
        return f"Konten #{self.pk or 'baru'}"


class BKContact(ContentBaseModel):
    """
    Kontak resmi guru BK atau layanan bimbingan sekolah.
    """

    service_name = models.CharField(
        max_length=150,
        verbose_name="Nama layanan"
    )

    description = models.TextField(
        blank=True,
        verbose_name="Deskripsi"
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Nomor telepon"
    )

    whatsapp = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Nomor WhatsApp"
    )

    email = models.EmailField(
        blank=True,
        verbose_name="Email"
    )

    location = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Lokasi"
    )

    service_hours = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Jam layanan"
    )

    is_placeholder = models.BooleanField(
        default=False,
        verbose_name="Kontak contoh",
        help_text=(
            "Aktifkan jika kontak hanya placeholder "
            "dan belum diverifikasi oleh sekolah."
        )
    )

    class Meta:
        ordering = ["order", "service_name"]
        verbose_name = "Kontak Guru BK"
        verbose_name_plural = "Kontak Guru BK"

    def __str__(self):
        return self.service_name


class EmergencyResource(ContentBaseModel):
    """
    Informasi sumber bantuan dan orang dewasa tepercaya.

    Model ini bukan layanan konseling darurat.
    """

    title = models.CharField(
        max_length=150,
        verbose_name="Nama sumber bantuan"
    )

    description = models.TextField(
        verbose_name="Deskripsi"
    )

    contact_phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Nomor kontak"
    )

    verified_at = models.DateField(null=True, blank=True, verbose_name="Diverifikasi pada")

    website_url = models.URLField(
        blank=True,
        verbose_name="Alamat website"
    )

    availability = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Ketersediaan layanan"
    )

    guidance = models.TextField(
        blank=True,
        verbose_name="Petunjuk menghubungi"
    )

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Sumber Bantuan"
        verbose_name_plural = "Sumber Bantuan"

    def __str__(self):
        return self.title


class PageContent(ContentBaseModel):
    """
    Konten halaman statis yang dikelola melalui Admin.
    """

    page_slug = models.SlugField(
        max_length=120,
        unique=True,
        verbose_name="Slug halaman"
    )

    title = models.CharField(
        max_length=200,
        verbose_name="Judul halaman"
    )

    summary = models.CharField(
        max_length=300,
        blank=True,
        verbose_name="Ringkasan"
    )

    body = models.TextField(
        verbose_name="Isi halaman"
    )

    class Meta:
        ordering = ["order", "page_slug"]
        verbose_name = "Konten Halaman"
        verbose_name_plural = "Konten Halaman"

    def __str__(self):
        return self.title


class PageStat(models.Model):
    """
    Statistik agregat kunjungan per halaman per tanggal.

    Tidak menyimpan alamat IP atau identitas pengunjung.
    """

    date = models.DateField(
        default=timezone.localdate,
        verbose_name="Tanggal"
    )

    page_slug = models.SlugField(
        max_length=120,
        verbose_name="Slug halaman"
    )

    views = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Jumlah kunjungan"
    )

    @property
    def visits(self):
        """Nama konseptual sesuai PRD; disimpan pada kolom legacy views."""
        return self.views

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Dibuat pada"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Diperbarui pada"
    )

    class Meta:
        ordering = ["-date", "page_slug"]
        verbose_name = "Statistik Halaman"
        verbose_name_plural = "Statistik Halaman"

        constraints = [
            models.UniqueConstraint(
                fields=["date", "page_slug"],
                name="unique_page_stat_date_slug"
            )
        ]

    def __str__(self):
        return f"{self.page_slug} - {self.date}"


class SiteSetting(models.Model):
    """Pengaturan situs tunggal yang dikelola Admin."""

    school_name = models.CharField(max_length=180, default="Sekolah", verbose_name="Nama sekolah")
    consent_text = models.TextField(
        default=(
            "DIRI+ menggunakan alias akun, kelas, dan data yang kamu pilih untuk disimpan, seperti "
            "jurnal refleksi atau permintaan bantuan. Tujuannya adalah mendukung latihan refleksi "
            "pribadi dan membantu percakapan dengan Guru BK bila kamu memilih membagikan entri. "
            "Jurnal disimpan secara pribadi dan catatan bebas dienkripsi. Guru BK kelasmu hanya "
            "dapat membaca entri jurnal yang kamu bagikan. Admin mengelola akun dan sistem, tetapi "
            "tidak dapat membaca isi jurnal atau catatan tindak lanjut. Kamu dapat mengubah atau "
            "menghapus jurnal dan menghapus akun melalui fitur yang tersedia. Masa simpan jurnal "
            "diatur sekolah melalui pengaturan DIRI+. DIRI+ bukan alat diagnosis dan bukan layanan "
            "konseling darurat."
        ),
        verbose_name="Teks persetujuan",
    )
    consent_version = models.CharField(max_length=40, default="1.0", verbose_name="Versi persetujuan")
    journal_retention_days = models.PositiveIntegerField(default=180, verbose_name="Masa retensi jurnal (hari)")
    feedback_enabled = models.BooleanField(default=False, verbose_name="Aktifkan umpan balik uji")
    admin_contact_name = models.CharField(max_length=150, blank=True, verbose_name="Nama kontak Admin")
    admin_contact_email = models.EmailField(blank=True, verbose_name="Email kontak Admin")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diperbarui pada")

    class Meta:
        verbose_name = "Pengaturan Situs"
        verbose_name_plural = "Pengaturan Situs"

    def __str__(self):
        return f"Pengaturan {self.school_name}"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class AuditLog(models.Model):
    """Log audit minimal; tidak menyimpan isi atau ringkasan data pribadi."""

    ACTION_CREATE = "create"
    ACTION_UPDATE = "update"
    ACTION_DELETE = "delete"
    ACTION_READ = "read"
    ACTION_RESET = "reset"
    ACTION_CHOICES = [
        (ACTION_CREATE, "Create"),
        (ACTION_READ, "Read"),
        (ACTION_UPDATE, "Update"),
        (ACTION_DELETE, "Delete"),
        (ACTION_RESET, "Reset password"),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="diri_plus_audit_logs",
        verbose_name="Pelaku",
    )
    action = models.CharField(max_length=12, choices=ACTION_CHOICES, verbose_name="Aksi")
    model = models.CharField(max_length=120, verbose_name="Model")
    object_id = models.CharField(max_length=64, blank=True, verbose_name="ID objek")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Waktu")

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Log Audit"
        verbose_name_plural = "Log Audit"
        indexes = [models.Index(fields=["model", "timestamp"], name="core_audit_model_ts_idx")]

    def __str__(self):
        return f"{self.action} {self.model} #{self.object_id}"


def write_audit(actor, action, obj_or_model, object_id=None):
    """Helper audit yang hanya menulis metadata aksi dan objek."""
    if hasattr(obj_or_model, "_meta"):
        model_label = obj_or_model._meta.label
        object_id = obj_or_model.pk
    else:
        model_label = str(obj_or_model)
    return AuditLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action,
        model=model_label[:120],
        object_id=str(object_id or "")[:64],
    )
