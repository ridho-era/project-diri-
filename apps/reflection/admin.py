from django.contrib import admin

from apps.reflection.models import (
    PauseStep,
    ReflectionQuestion,
    Strategy,
)

from apps.core.admin_mixins import ContentAuditAdminMixin


@admin.register(PauseStep)
class PauseStepAdmin(ContentAuditAdminMixin, admin.ModelAdmin):

    list_display = (
        "title",
        "duration_seconds",
        "is_published",
        "order",
        "updated_at",
    )

    list_filter = ("is_published",)

    search_fields = (
        "title",
        "instruction",
    )

    ordering = ("order", "id")

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(ReflectionQuestion)
class ReflectionQuestionAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "text",
        "stage",
        "is_optional",
        "is_published",
        "order",
    )

    list_filter = (
        "stage",
        "is_optional",
        "is_published",
    )

    search_fields = (
        "text",
        "hint",
    )

    ordering = ("order", "stage")

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Strategy)
class StrategyAdmin(ContentAuditAdminMixin, admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
        "kind",
        "is_published",
        "order",
        "updated_at",
    )

    list_filter = (
        "kind",
        "is_published",
    )

    search_fields = (
        "name",
        "summary",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    ordering = ("order", "name")

    readonly_fields = (
        "created_at",
        "updated_at",
    )