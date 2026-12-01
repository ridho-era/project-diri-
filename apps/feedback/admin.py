from django.contrib import admin

from apps.feedback.models import (
    FeedbackSession,
    FeedbackAnswer,
    TaskObservation,
)


class FeedbackAnswerInline(admin.TabularInline):

    model = FeedbackAnswer

    extra = 0

    fields = (
        "score_reading",
        "score_navigation",
        "score_comfort",
        "score_access",
        "liked",
        "suggestion",
    )


class TaskObservationInline(admin.TabularInline):

    model = TaskObservation

    extra = 0

    fields = (
        "task_number",
        "completed",
        "needed_help",
        "duration_seconds",
        "obstacle",
    )


@admin.register(FeedbackSession)
class FeedbackSessionAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "date",
        "device",
        "created_at",
    )

    list_filter = (
        "date",
        "device",
    )

    search_fields = (
        "code",
        "observer_note",
    )

    ordering = (
        "-date",
        "code",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        FeedbackAnswerInline,
        TaskObservationInline,
    ]


@admin.register(FeedbackAnswer)
class FeedbackAnswerAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "session",
        "score_reading",
        "score_navigation",
        "score_comfort",
        "score_access",
        "submitted_at",
    )

    list_filter = (
        "score_reading",
        "score_navigation",
        "score_comfort",
        "score_access",
        "submitted_at",
    )

    search_fields = (
        "session__code",
        "liked",
        "suggestion",
    )

    ordering = (
        "-submitted_at",
    )

    readonly_fields = (
        "submitted_at",
    )


@admin.register(TaskObservation)
class TaskObservationAdmin(admin.ModelAdmin):

    list_display = (
        "session",
        "task_number",
        "completed",
        "needed_help",
        "duration_seconds",
    )

    list_filter = (
        "task_number",
        "completed",
        "needed_help",
    )

    search_fields = (
        "session__code",
        "obstacle",
    )

    ordering = (
        "session",
        "task_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )