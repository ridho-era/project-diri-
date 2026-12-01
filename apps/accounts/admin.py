from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import User
from apps.core.admin_mixins import ContentAuditAdminMixin
from apps.school.models import StudentProfile


@admin.register(User)
class DIRIUserAdmin(ContentAuditAdminMixin, UserAdmin):
    """Admin darurat menampilkan data minimum; nama dan email tidak dipakai."""

    list_display = ("username", "role", "is_active", "must_change_password", "last_login")
    list_filter = ("role", "is_active", "must_change_password")
    ordering = ("role", "username")
    search_fields = ("username",)
    readonly_fields = ("deactivated_at", "last_login", "date_joined")

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Status akun", {"fields": ("is_active", "is_staff", "is_superuser")}),
        ("DIRI+", {"fields": ("role", "must_change_password", "deactivated_at")}),
        ("Riwayat", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "password1", "password2", "role", "is_staff", "is_superuser", "must_change_password"),
        }),
    )

    def has_add_permission(self, request):
        # Akun Admin dibuat melalui createsuperuser; Guru BK dan siswa melalui panel Admin.
        return False

    def has_delete_permission(self, request, obj=None):
        if obj and obj.role == User.ROLE_COUNSELOR and StudentProfile.objects.filter(school_class__owner=obj).exists():
            return False
        return super().has_delete_permission(request, obj)
