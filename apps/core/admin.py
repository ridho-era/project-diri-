from django.contrib import admin

from apps.core.models import (
    BKContact,
    EmergencyResource,
    PageContent,
    PageStat,
    AuditLog,
    SiteSetting,
)

from apps.core.admin_mixins import ContentAuditAdminMixin


@admin.register(BKContact)
class BKContactAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "service_name",
        "phone",
        "email",
        "location",
        "is_placeholder",
        "is_published",
        "order",
    )

    list_filter = (
        "is_placeholder",
        "is_published",
    )

    search_fields = (
        "service_name",
        "description",
        "phone",
        "email",
        "location",
    )

    ordering = (
        "order",
        "service_name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(EmergencyResource)
class EmergencyResourceAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "title",
        "contact_phone",
        "availability",
        "is_published",
        "order",
    )

    list_filter = (
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "contact_phone",
    )

    ordering = (
        "order",
        "title",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(PageContent)
class PageContentAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "title",
        "page_slug",
        "is_published",
        "order",
        "updated_at",
    )

    list_filter = (
        "is_published",
    )

    search_fields = (
        "title",
        "page_slug",
        "summary",
        "body",
    )

    prepopulated_fields = {
        "page_slug": ("title",),
    }

    ordering = (
        "order",
        "page_slug",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(PageStat)
class PageStatAdmin(admin.ModelAdmin):

    list_display = (
        "date",
        "page_slug",
        "visits",
        "updated_at",
    )

    list_filter = (
        "date",
        "page_slug",
    )

    search_fields = (
        "page_slug",
    )

    ordering = (
        "-date",
        "page_slug",
    )

    readonly_fields = (
        "date",
        "page_slug",
        "visits",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "actor", "action", "model", "object_id")
    list_filter = ("action", "model", "timestamp")
    search_fields = ("actor__username", "model", "object_id")
    ordering = ("-timestamp",)
    readonly_fields = ("actor", "action", "model", "object_id", "timestamp")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(SiteSetting)
class SiteSettingAdmin(ContentAuditAdminMixin, admin.ModelAdmin):
    list_display = ("school_name", "consent_version", "journal_retention_days", "feedback_enabled", "updated_at")
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
