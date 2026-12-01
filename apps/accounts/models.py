from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class DIRIUserManager(BaseUserManager):
    """Manager akun tanpa atribut email atau nama lengkap."""

    use_in_migrations = True

    def _create_user(self, username, password, **extra_fields):
        if not username:
            raise ValueError("Alias/username wajib diisi.")
        username = self.model.normalize_username(username)
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, password=None, **extra_fields):
        extra_fields.setdefault("role", self.model.ROLE_STUDENT)
        extra_fields.setdefault("is_staff", extra_fields.get("role") == self.model.ROLE_ADMIN)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(username, password, **extra_fields)

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault("role", self.model.ROLE_ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("must_change_password", False)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser harus memiliki is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser harus memiliki is_superuser=True.")
        if extra_fields.get("role") != self.model.ROLE_ADMIN:
            raise ValueError("Superuser DIRI+ harus memiliki role=admin.")
        return self._create_user(username, password, **extra_fields)


class User(AbstractUser):
    # AbstractUser mewariskan field nama lengkap/email yang dilarang oleh PRD.
    first_name = None
    last_name = None
    email = None

    REQUIRED_FIELDS = []
    ROLE_STUDENT = "siswa"
    ROLE_COUNSELOR = "guru_bk"
    ROLE_ADMIN = "admin"
    ROLE_CHOICES = [
        (ROLE_STUDENT, "Siswa"),
        (ROLE_COUNSELOR, "Guru BK"),
        (ROLE_ADMIN, "Admin"),
    ]

    role = models.CharField(
        max_length=12,
        choices=ROLE_CHOICES,
        default=ROLE_STUDENT,
        db_index=True,
        verbose_name="Peran",
    )
    must_change_password = models.BooleanField(
        default=False,
        verbose_name="Wajib mengganti password",
    )
    deactivated_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Dinonaktifkan pada",
    )

    objects = DIRIUserManager()

    class Meta:
        verbose_name = "Akun"
        verbose_name_plural = "Akun"
        ordering = ["role", "username"]

    def save(self, *args, **kwargs):
        if self.is_active:
            self.deactivated_at = None
        elif self.deactivated_at is None:
            self.deactivated_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def dashboard_url(self):
        return {
            self.ROLE_STUDENT: "/siswa/",
            self.ROLE_COUNSELOR: "/guru/",
            self.ROLE_ADMIN: "/admin-panel/",
        }.get(self.role, "/")
