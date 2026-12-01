from apps.core.models import write_audit


class ContentAuditAdminMixin:
    """Audit perubahan konten tanpa menulis isi atau representasi objek."""

    def save_model(self, request, obj, form, change):
        is_new = not change
        super().save_model(request, obj, form, change)
        write_audit(request.user, "create" if is_new else "update", obj)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            write_audit(request.user, "delete", obj)
            obj.delete()
        for obj in instances:
            is_new = obj._state.adding
            obj.save()
            write_audit(request.user, "create" if is_new else "update", obj)
        formset.save_m2m()

    def delete_model(self, request, obj):
        write_audit(request.user, "delete", obj)
        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            write_audit(request.user, "delete", obj)
        super().delete_queryset(request, queryset)
