from django.contrib import admin

from apps.situations.models import (
    SituationCard,
    SituationEmotion,
)

from apps.core.admin_mixins import ContentAuditAdminMixin


class SituationEmotionInline(admin.TabularInline):

    model = SituationEmotion

    extra = 1

    fields = (
        "emotion",
    )

    autocomplete_fields = (
        "emotion",
    )


@admin.register(SituationCard)
class SituationCardAdmin(
    ContentAuditAdminMixin,
    admin.ModelAdmin
):

    list_display = (
        "title",
        "category",
        "slug",
        "is_published",
        "order",
        "updated_at",
    )

    list_filter = (
        "category",
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "educational_note",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("title",),
    }

    ordering = (
        "order",
        "title",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        SituationEmotionInline,
    ]