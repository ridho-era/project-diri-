from django.contrib import admin

from apps.core.admin_mixins import ContentAuditAdminMixin
from apps.school.models import SchoolClass, StudentProfile


@admin.register(SchoolClass)
class SchoolClassAdmin(ContentAuditAdminMixin, admin.ModelAdmin):
    list_display = ("name", "school_year", "owner", "join_code", "is_active", "join_enabled")
    list_filter = ("school_year", "is_active", "join_enabled")
    search_fields = ("name", "join_code", "owner__username")
    readonly_fields = ("created_at", "updated_at")

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "owner":
            from apps.accounts.models import User
            kwargs["queryset"] = User.objects.filter(role=User.ROLE_COUNSELOR, is_active=True).order_by("username")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.student_profiles.exists():
            return False
        return super().has_delete_permission(request, obj)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "school_class", "consent_version", "consent_at")
    search_fields = ("user__username", "school_class__name")
    list_filter = ("school_class", "consent_version")
    readonly_fields = ("user", "school_class", "consent_version", "consent_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
