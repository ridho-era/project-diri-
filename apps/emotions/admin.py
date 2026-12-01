from django.contrib import admin

from apps.emotions.models import (
    Emotion,
    EmotionStrategy,
)

from apps.core.admin_mixins import ContentAuditAdminMixin


class EmotionStrategyInline(admin.TabularInline):

    model = EmotionStrategy
    extra = 1

    fields = (
        "strategy",
        "note",
    )

    autocomplete_fields = ("strategy",)


@admin.register(Emotion)
class EmotionAdmin(ContentAuditAdminMixin, admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
        "is_published",
        "order",
        "updated_at",
    )

    list_filter = ("is_published",)

    search_fields = (
        "name",
        "description",
        "common_signs",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    ordering = ("order", "name")

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        EmotionStrategyInline,
    ]


@admin.register(EmotionStrategy)
class EmotionStrategyAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "emotion",
        "strategy",
        "note",
    )

    list_filter = (
        "emotion",
        "strategy",
    )

    search_fields = (
        "emotion__name",
        "strategy__name",
        "note",
    )

    autocomplete_fields = (
        "emotion",
        "strategy",
    )