from django.core.validators import RegexValidator
from django.db import models

from apps.core.models import ContentBaseModel


class Emotion(ContentBaseModel):
    """
    Data emosi untuk materi psikoedukasi.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nama emosi"
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        verbose_name="Slug"
    )

    description = models.TextField(
        verbose_name="Deskripsi"
    )

    common_signs = models.TextField(
        blank=True,
        verbose_name="Tanda yang mungkin dirasakan"
    )

    sample_expression = models.TextField(
        blank=True,
        verbose_name="Contoh ungkapan"
    )

    color_hex = models.CharField(
        max_length=7,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^#[0-9A-Fa-f]{6}$",
                message="Gunakan format warna HEX, contoh #AABBCC."
            )
        ],
        verbose_name="Warna HEX"
    )

    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Nama ikon"
    )

    example = models.TextField(blank=True, verbose_name="Contoh")
    color = models.CharField(max_length=7, blank=True, verbose_name="Warna")

    @property
    def display_example(self):
        return self.example or self.sample_expression

    @property
    def display_color(self):
        return self.color or self.color_hex

    nuance_note = models.TextField(
        blank=True,
        verbose_name="Catatan perbedaan pengalaman"
    )

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Emosi"
        verbose_name_plural = "Daftar Emosi"

    def __str__(self):
        return self.name


class EmotionStrategy(models.Model):
    """
    Relasi antara emosi dan strategi respons adaptif.

    Relasi ini hanya menunjukkan keterkaitan materi,
    bukan rekomendasi otomatis berdasarkan kondisi siswa.
    """

    emotion = models.ForeignKey(
        Emotion,
        on_delete=models.PROTECT,
        related_name="emotion_strategies",
        verbose_name="Emosi"
    )

    strategy = models.ForeignKey(
        "reflection.Strategy",
        on_delete=models.PROTECT,
        related_name="emotion_strategies",
        verbose_name="Strategi"
    )

    note = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Catatan hubungan"
    )

    class Meta:
        ordering = ["emotion__order", "strategy__order"]
        verbose_name = "Relasi Emosi dan Strategi"
        verbose_name_plural = "Relasi Emosi dan Strategi"

        constraints = [
            models.UniqueConstraint(
                fields=["emotion", "strategy"],
                name="unique_emotion_strategy"
            )
        ]

    def __str__(self):
        return f"{self.emotion} - {self.strategy}"