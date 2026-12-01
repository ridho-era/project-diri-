from django.db import models

from apps.core.models import ContentBaseModel
from apps.emotions.models import Emotion


class SituationCard(ContentBaseModel):
    """
    Kartu situasi sehari-hari untuk aktivitas pengenalan emosi.
    """

    CATEGORY_SCHOOL = "school"
    CATEGORY_FRIENDSHIP = "friendship"
    CATEGORY_FAMILY = "family"
    CATEGORY_SELF = "self"

    CATEGORY_CHOICES = [
        (CATEGORY_SCHOOL, "Sekolah"),
        (CATEGORY_FRIENDSHIP, "Pertemanan"),
        (CATEGORY_FAMILY, "Keluarga"),
        (CATEGORY_SELF, "Diri sendiri"),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name="Judul situasi"
    )

    slug = models.SlugField(
        max_length=220,
        unique=True,
        verbose_name="Slug"
    )

    description = models.TextField(
        verbose_name="Deskripsi situasi"
    )

    educational_note = models.TextField(
        default=(
            "Tidak ada jawaban tunggal yang benar. "
            "Setiap orang dapat merasakan hal berbeda "
            "ketika menghadapi situasi yang sama. "
            "Kamu boleh memilih emosi lain jika contoh "
            "yang tersedia belum sesuai."
        ),
        verbose_name="Catatan edukatif",
        help_text=(
            "Umpan balik yang ditampilkan setelah siswa "
            "memilih kemungkinan emosi. Gunakan bahasa "
            "sederhana dan tidak menghakimi."
        )
    )

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_SCHOOL,
        verbose_name="Kategori"
    )

    emotions = models.ManyToManyField(
        Emotion,
        through="SituationEmotion",
        related_name="situations",
        verbose_name="Kemungkinan emosi"
    )

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Kartu Situasi"
        verbose_name_plural = "Kartu Situasi"

    def __str__(self):
        return self.title


class SituationEmotion(models.Model):
    """
    Relasi situasi dengan kemungkinan emosi.

    Hanya berisi relasi materi, bukan pilihan siswa.
    """

    situation = models.ForeignKey(
        SituationCard,
        on_delete=models.PROTECT,
        related_name="situation_emotions",
        verbose_name="Situasi"
    )

    emotion = models.ForeignKey(
        Emotion,
        on_delete=models.PROTECT,
        related_name="situation_emotions",
        verbose_name="Emosi"
    )

    educational_note = models.TextField(
        blank=True,
        default="",
        verbose_name="Catatan edukatif untuk pilihan ini",
    )

    class Meta:
        ordering = ["situation__order", "emotion__order"]
        verbose_name = "Relasi Situasi dan Emosi"
        verbose_name_plural = "Relasi Situasi dan Emosi"

        constraints = [
            models.UniqueConstraint(
                fields=["situation", "emotion"],
                name="unique_situation_emotion"
            )
        ]

    def __str__(self):
        return f"{self.situation} - {self.emotion}"