import csv
import secrets
import string
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models.deletion import ProtectedError

from apps.accounts.forms import AliasForm
from apps.accounts.models import User
from apps.accounts.rbac import role_required
from apps.core.models import AuditLog, BKContact, EmergencyResource, PageContent, PageStat, SiteSetting, write_audit
from apps.dashboard.forms import (
    CONTENT_TYPES, AdminSchoolClassForm, SchoolClassForm, SiteSettingForm,
    StaffCreateForm, StaffUpdateForm, StudentAccountCreateForm, TeacherHelpUpdateForm,
)
from apps.emotions.models import Emotion
from apps.feedback.models import FeedbackAnswer, FeedbackSession, TaskObservation
from apps.reflection.forms import HelpRequestForm, JournalEntryForm
from apps.reflection.models import HelpRequest, JournalEntry, Strategy
from apps.school.models import SchoolClass, StudentProfile
from apps.situations.models import SituationCard, SituationEmotion


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _audit(request, action, obj_or_model, object_id=None):
    return write_audit(request.user, action, obj_or_model, object_id)


def _owned_profile_or_404(request, user_id):
    return get_object_or_404(
        StudentProfile.objects.select_related("user", "school_class"),
        user_id=user_id,
        school_class__owner=request.user,
    )


def _journal_or_404(request, pk):
    return get_object_or_404(JournalEntry.objects.select_related("emotion", "chosen_strategy"), pk=pk, student=request.user)


def _help_request_qs(request):
    return HelpRequest.objects.filter(student__student_profile__school_class__owner=request.user).select_related("student", "handled_by")


def _content_config(kind):
    config = CONTENT_TYPES.get(kind)
    if config is None:
        from django.http import Http404
        raise Http404
    return config


def _content_is_in_use(obj):
    if isinstance(obj, Emotion):
        return obj.situation_emotions.exists() or obj.emotion_strategies.exists()
    if isinstance(obj, SituationCard):
        return obj.situation_emotions.exists()
    if isinstance(obj, Strategy):
        return obj.emotion_strategies.exists()
    return False


def _content_queryset(model):
    return model.objects.all().order_by("order", "pk")


# ---------------------------------------------------------------------------
# Student dashboard and personal data
# ---------------------------------------------------------------------------

@role_required(User.ROLE_STUDENT)
def student_home(request):
    profile = get_object_or_404(StudentProfile.objects.select_related("school_class"), user=request.user)
    journals = JournalEntry.objects.filter(student=request.user)
    requests = HelpRequest.objects.filter(student=request.user)
    return render(request, "siswa/home.html", {
        "profile": profile,
        "journal_count": journals.count(),
        "request_count": requests.count(),
        "recent_journals": journals[:5],
        "recent_requests": requests[:5],
    })


@role_required(User.ROLE_STUDENT)
def journal_list(request):
    entries = JournalEntry.objects.filter(student=request.user).select_related("emotion", "chosen_strategy")
    month = request.GET.get("bulan", "").strip()
    emotion_id = request.GET.get("emosi", "").strip()
    if month:
        try:
            year, month_number = [int(part) for part in month.split("-")]
            entries = entries.filter(entry_date__year=year, entry_date__month=month_number)
        except (ValueError, TypeError):
            month = ""
    if emotion_id.isdigit():
        entries = entries.filter(emotion_id=int(emotion_id))
    return render(request, "siswa/journal_list.html", {
        "entries": entries,
        "month_filter": month,
        "emotion_filter": emotion_id,
        "emotions": Emotion.objects.filter(is_published=True).order_by("name"),
    })


@role_required(User.ROLE_STUDENT)
def journal_new(request):
    form = JournalEntryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        entry.student = request.user
        entry.save()
        write_audit(request.user, "create", entry)
        messages.success(request, "Entri jurnal tersimpan secara pribadi.")
        return redirect("dashboard:journal_detail", pk=entry.pk)
    return render(request, "siswa/journal_form.html", {"form": form, "page_title": "Tambah jurnal"})


@role_required(User.ROLE_STUDENT)
def journal_detail(request, pk):
    entry = _journal_or_404(request, pk)
    return render(request, "siswa/journal_detail.html", {"entry": entry})


@role_required(User.ROLE_STUDENT)
def journal_update(request, pk):
    entry = _journal_or_404(request, pk)
    form = JournalEntryForm(request.POST or None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", entry)
        messages.success(request, "Jurnal berhasil diperbarui.")
        return redirect("dashboard:journal_detail", pk=entry.pk)
    return render(request, "siswa/journal_form.html", {"form": form, "page_title": "Ubah jurnal", "entry": entry})


@role_required(User.ROLE_STUDENT)
def journal_delete(request, pk):
    entry = _journal_or_404(request, pk)
    if request.method == "POST":
        object_id = entry.pk
        write_audit(request.user, "delete", "reflection.JournalEntry", object_id)
        entry.delete()
        messages.success(request, "Entri jurnal telah dihapus permanen.")
        return redirect("dashboard:journal_list")
    return render(request, "siswa/confirm_delete.html", {"object": entry, "page_title": "Hapus jurnal", "warning": "Penghapusan ini permanen dan tidak dapat dibatalkan."})


@role_required(User.ROLE_STUDENT)
@require_POST
def journal_share(request, pk):
    entry = _journal_or_404(request, pk)
    should_share = request.POST.get("shared") == "1"
    entry.shared_with_teacher = should_share
    entry.shared_at = timezone.now() if should_share else None
    if not should_share:
        entry.teacher_read_at = None
    entry.save(update_fields=["shared_with_teacher", "shared_at", "teacher_read_at", "updated_at"])
    write_audit(request.user, "update", entry)
    messages.success(request, "Entri dibagikan kepada Guru BK kelasmu." if should_share else "Akses Guru BK telah dicabut.")
    return redirect("dashboard:journal_detail", pk=entry.pk)


@role_required(User.ROLE_STUDENT)
def journal_export(request):
    entries = JournalEntry.objects.filter(student=request.user).select_related("emotion", "chosen_strategy")
    lines = ["EKSPOR JURNAL DIRI+", f"Alias: {request.user.username}", "", "Jurnal ini bukan pemantauan."]
    for entry in entries:
        lines.extend([
            "", "-" * 40, f"Tanggal: {entry.entry_date}",
            f"Situasi: {entry.situation or '-'}",
            f"Emosi: {entry.emotion.name if entry.emotion else '-'}",
            f"Intensitas: {entry.intensity or '-'}",
            f"Kebutuhan: {entry.need or '-'}",
            f"Strategi: {entry.chosen_strategy.display_title if entry.chosen_strategy else '-'}",
            f"Catatan: {entry.note or '-'}",
            f"Dibagikan ke Guru BK: {'Ya' if entry.shared_with_teacher else 'Tidak'}",
        ])
    response = HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="jurnal-diri-plus.txt"'
    return response


@role_required(User.ROLE_STUDENT)
def help_request_list(request):
    requests = HelpRequest.objects.filter(student=request.user)
    return render(request, "siswa/help_list.html", {"requests": requests})


@role_required(User.ROLE_STUDENT)
def help_request_new(request):
    form = HelpRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.student = request.user
        item.save()
        write_audit(request.user, "create", item)
        messages.success(request, "Permintaan bantuan telah dikirim kepada Guru BK kelasmu.")
        return redirect("dashboard:help_list")
    return render(request, "siswa/help_form.html", {"form": form, "page_title": "Minta bantuan"})


@role_required(User.ROLE_STUDENT)
def help_request_update(request, pk):
    item = get_object_or_404(HelpRequest, pk=pk, student=request.user)
    if item.status != HelpRequest.STATUS_NEW:
        messages.error(request, "Permintaan hanya dapat diubah selama statusnya masih Baru.")
        return redirect("dashboard:help_list")
    form = HelpRequestForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", item)
        messages.success(request, "Permintaan berhasil diperbarui.")
        return redirect("dashboard:help_list")
    return render(request, "siswa/help_form.html", {"form": form, "page_title": "Ubah permintaan bantuan"})


@role_required(User.ROLE_STUDENT)
def help_request_delete(request, pk):
    item = get_object_or_404(HelpRequest, pk=pk, student=request.user)
    if request.method == "POST":
        write_audit(request.user, "delete", "reflection.HelpRequest", item.pk)
        item.delete()
        messages.success(request, "Permintaan bantuan telah ditarik.")
        return redirect("dashboard:help_list")
    return render(request, "siswa/confirm_delete.html", {"object": item, "page_title": "Tarik permintaan bantuan", "warning": "Permintaan ini akan dihapus permanen."})


@role_required(User.ROLE_STUDENT)
def student_profile(request):
    alias_form = AliasForm(request.POST or None, instance=request.user)
    if request.method == "POST" and alias_form.is_valid():
        alias_form.save()
        write_audit(request.user, "update", request.user)
        messages.success(request, "Alias berhasil diperbarui.")
        return redirect("dashboard:student_profile")
    return render(request, "siswa/profile.html", {"form": alias_form})


@role_required(User.ROLE_STUDENT)
def student_delete_account(request):
    if request.method == "POST":
        password = request.POST.get("password", "")
        if request.user.check_password(password):
            user = request.user
            user_id = user.pk
            with transaction.atomic():
                write_audit(user, "delete", "accounts.User", user_id)
                user.delete()
            logout(request)
            messages.success(request, "Akun dan data jurnal serta permintaan bantuan telah dihapus.")
            return redirect("core:home")
        messages.error(request, "Password tidak sesuai. Akun belum dihapus.")
    return render(request, "siswa/delete_account.html")


# ---------------------------------------------------------------------------
# Guru BK dashboard, classes, students, shared journals, help requests
# ---------------------------------------------------------------------------

@role_required(User.ROLE_COUNSELOR)
def teacher_home(request):
    classes = SchoolClass.objects.filter(owner=request.user)
    profiles = StudentProfile.objects.filter(school_class__owner=request.user, user__is_active=True)
    pending = _help_request_qs(request).filter(status=HelpRequest.STATUS_NEW).count()
    return render(request, "guru/home.html", {
        "class_count": classes.count(),
        "student_count": profiles.count(),
        "pending_count": pending,
        "classes": classes,
        "page_stats": PageStat.objects.order_by("-date", "page_slug")[:30],
    })


@role_required(User.ROLE_COUNSELOR)
def teacher_class_list(request):
    classes = SchoolClass.objects.filter(owner=request.user).annotate(total_students=Count("student_profiles"))
    return render(request, "guru/class_list.html", {"classes": classes})


@role_required(User.ROLE_COUNSELOR)
def teacher_class_new(request):
    form = SchoolClassForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.owner = request.user
        obj.save()
        write_audit(request.user, "create", obj)
        messages.success(request, f"Kelas dibuat. Kode gabung: {obj.join_code}")
        return redirect("dashboard:teacher_class_list")
    return render(request, "guru/form.html", {"form": form, "page_title": "Tambah kelas", "back_url": "dashboard:teacher_class_list"})


@role_required(User.ROLE_COUNSELOR)
def teacher_class_update(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk, owner=request.user)
    form = SchoolClassForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", obj)
        messages.success(request, "Kelas diperbarui.")
        return redirect("dashboard:teacher_class_list")
    return render(request, "guru/form.html", {"form": form, "page_title": "Ubah kelas", "back_url": "dashboard:teacher_class_list"})


@role_required(User.ROLE_COUNSELOR)
def teacher_class_delete(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk, owner=request.user)
    has_students = obj.student_profiles.exists()
    if request.method == "POST":
        if has_students:
            obj.is_active = False
            obj.join_enabled = False
            obj.save(update_fields=["is_active", "join_enabled", "updated_at"])
            write_audit(request.user, "update", obj)
            messages.warning(request, "Kelas masih memiliki siswa, sehingga dinonaktifkan dan tidak dihapus.")
        else:
            write_audit(request.user, "delete", obj)
            obj.delete()
            messages.success(request, "Kelas dihapus.")
        return redirect("dashboard:teacher_class_list")
    return render(request, "guru/confirm_delete.html", {
        "object": obj,
        "page_title": "Hapus / nonaktifkan kelas",
        "warning": "Kelas berisi siswa dan hanya dapat dinonaktifkan." if has_students else "Kelas kosong akan dihapus permanen.",
    })


@role_required(User.ROLE_COUNSELOR)
@require_POST
def teacher_class_code(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk, owner=request.user)
    action = request.POST.get("action")
    if action == "regenerate":
        new_code = obj.regenerate_join_code()
        obj.join_enabled = True
        obj.is_active = True
        obj.save(update_fields=["join_enabled", "is_active", "updated_at"])
        messages.success(request, f"Kode gabung baru: {new_code}")
    elif action == "disable":
        obj.join_enabled = False
        obj.save(update_fields=["join_enabled", "updated_at"])
        messages.success(request, "Kode gabung dinonaktifkan. Siswa yang sudah terdaftar tetap terhubung.")
    elif action == "enable":
        obj.join_enabled = True
        obj.is_active = True
        obj.save(update_fields=["join_enabled", "is_active", "updated_at"])
        messages.success(request, "Kode gabung diaktifkan kembali.")
    write_audit(request.user, "update", obj)
    return redirect("dashboard:teacher_class_list")


@role_required(User.ROLE_COUNSELOR)
def teacher_student_list(request):
    base_profiles = StudentProfile.objects.filter(
        school_class__owner=request.user
    ).select_related("user", "school_class").order_by("school_class__name", "user__username")
    total_students = base_profiles.count()
    active_students = base_profiles.filter(user__is_active=True).count()
    inactive_students = total_students - active_students

    profiles = base_profiles
    search_query = request.GET.get("q", "").strip()[:80]
    selected_class = request.GET.get("kelas", "").strip()
    selected_status = request.GET.get("status", "").strip()
    if search_query:
        profiles = profiles.filter(user__username__icontains=search_query)
    if selected_class.isdigit():
        profiles = profiles.filter(school_class_id=int(selected_class))
    else:
        selected_class = ""
    if selected_status == "aktif":
        profiles = profiles.filter(user__is_active=True)
    elif selected_status == "nonaktif":
        profiles = profiles.filter(user__is_active=False)
    else:
        selected_status = ""

    filter_classes = SchoolClass.objects.filter(owner=request.user).order_by("name")
    classes = filter_classes.filter(is_active=True)
    return render(request, "guru/student_list.html", {
        "profiles": profiles,
        "classes": classes,
        "filter_classes": filter_classes,
        "total_students": total_students,
        "active_students": active_students,
        "inactive_students": inactive_students,
        "search_query": search_query,
        "selected_class": selected_class,
        "selected_status": selected_status,
    })


@role_required(User.ROLE_COUNSELOR)
@require_POST
def teacher_student_status(request, user_id):
    profile = _owned_profile_or_404(request, user_id)
    profile.user.is_active = not profile.user.is_active
    profile.user.save(update_fields=["is_active", "deactivated_at"])
    write_audit(request.user, "update", profile.user)
    messages.success(request, "Status akun siswa diperbarui.")
    return redirect("dashboard:teacher_student_list")


@role_required(User.ROLE_COUNSELOR)
@require_POST
def teacher_student_transfer(request, user_id):
    profile = _owned_profile_or_404(request, user_id)
    destination_id = request.POST.get("school_class")
    destination = get_object_or_404(SchoolClass, pk=destination_id, owner=request.user, is_active=True)
    profile.school_class = destination
    profile.save(update_fields=["school_class"])
    write_audit(request.user, "update", profile.user)
    messages.success(request, "Siswa dipindahkan ke kelas yang dipilih.")
    return redirect("dashboard:teacher_student_list")


@role_required(User.ROLE_COUNSELOR)
def teacher_student_reset_password(request, user_id):
    profile = _owned_profile_or_404(request, user_id)
    temporary_password = None
    if request.method == "POST":
        temporary_password = secrets.token_urlsafe(10)[:14]
        profile.user.set_password(temporary_password)
        profile.user.must_change_password = True
        profile.user.save(update_fields=["password", "must_change_password"])
        write_audit(request.user, "reset", profile.user)
        return render(request, "guru/reset_password_done.html", {"profile": profile, "temporary_password": temporary_password})
    return render(request, "guru/confirm_delete.html", {
        "object": profile.user,
        "page_title": "Reset password siswa",
        "warning": "Password sementara akan dibuat dan siswa wajib menggantinya saat masuk berikutnya.",
        "confirm_label": "Buat password sementara",
    })


@role_required(User.ROLE_COUNSELOR)
def teacher_student_delete(request, user_id):
    profile = _owned_profile_or_404(request, user_id)
    if request.method == "POST":
        user = profile.user
        user_id_value = user.pk
        with transaction.atomic():
            write_audit(request.user, "delete", "accounts.User", user_id_value)
            user.delete()
        messages.success(request, "Akun dan seluruh data siswa telah dihapus.")
        return redirect("dashboard:teacher_student_list")
    return render(request, "guru/confirm_delete.html", {"object": profile.user, "page_title": "Hapus akun siswa", "warning": "Profil, jurnal, dan permintaan bantuan akan dihapus permanen."})


@role_required(User.ROLE_COUNSELOR)
def teacher_shared_journal_list(request):
    entries = JournalEntry.objects.filter(
        shared_with_teacher=True,
        student__student_profile__school_class__owner=request.user,
    ).select_related("student", "emotion", "chosen_strategy")
    return render(request, "guru/shared_journal_list.html", {"entries": entries})


@role_required(User.ROLE_COUNSELOR)
def teacher_shared_journal_detail(request, pk):
    entry = get_object_or_404(
        JournalEntry.objects.select_related("student", "emotion", "chosen_strategy"),
        pk=pk,
        shared_with_teacher=True,
        student__student_profile__school_class__owner=request.user,
    )
    if entry.teacher_read_at is None:
        entry.teacher_read_at = timezone.now()
        entry.save(update_fields=["teacher_read_at"])
        write_audit(request.user, "read", entry)
    return render(request, "guru/shared_journal_detail.html", {"entry": entry})


@role_required(User.ROLE_COUNSELOR)
def teacher_help_list(request):
    requests = _help_request_qs(request)
    selected_status = request.GET.get("status", "")
    valid_statuses = {choice[0] for choice in HelpRequest.STATUS_CHOICES}
    if selected_status in valid_statuses:
        requests = requests.filter(status=selected_status)
    return render(request, "guru/help_list.html", {"requests": requests, "selected_status": selected_status, "statuses": HelpRequest.STATUS_CHOICES})


@role_required(User.ROLE_COUNSELOR)
def teacher_help_detail(request, pk):
    item = get_object_or_404(_help_request_qs(request), pk=pk)
    if request.method == "POST":
        form = TeacherHelpUpdateForm(request.POST)
        if form.is_valid():
            item.status = form.cleaned_data["status"]
            item.teacher_note = form.cleaned_data["teacher_note"]
            item.handled_by = request.user
            item.save(update_fields=["status", "teacher_note", "handled_by", "updated_at"])
            write_audit(request.user, "update", item)
            messages.success(request, "Tindak lanjut diperbarui.")
            return redirect("dashboard:teacher_help_detail", pk=item.pk)
    else:
        if item.status == HelpRequest.STATUS_NEW:
            item.status = HelpRequest.STATUS_READ
            item.handled_by = request.user
            item.save(update_fields=["status", "handled_by", "updated_at"])
            write_audit(request.user, "read", item)
        form = TeacherHelpUpdateForm(initial={"status": item.status, "teacher_note": item.teacher_note})
    return render(request, "guru/help_detail.html", {"item": item, "form": form})


@role_required(User.ROLE_COUNSELOR)
def teacher_summary(request):
    students = StudentProfile.objects.filter(school_class__owner=request.user, user__is_active=True)
    student_count = students.count()
    if student_count < 5:
        return render(request, "guru/summary.html", {"eligible": False, "student_count": student_count})
    student_ids = students.values_list("user_id", flat=True)
    journals = JournalEntry.objects.filter(student_id__in=student_ids, shared_with_teacher=True)

    # Kelompokkan minggu di Python, bukan memakai TruncWeek pada MySQL.
    # TruncWeek dapat memerlukan tabel zona waktu MySQL yang belum tentu
    # terpasang pada instalasi Laragon. Data yang dihitung tetap hanya jurnal
    # yang dibagikan secara aktif oleh siswa di kelas Guru BK ini.
    weekly_counts = {}
    for created_at in journals.values_list("created_at", flat=True).iterator():
        local_date = (
            timezone.localtime(created_at).date()
            if timezone.is_aware(created_at)
            else created_at.date()
        )
        week_start = local_date - timedelta(days=local_date.weekday())
        weekly_counts[week_start] = weekly_counts.get(week_start, 0) + 1
    weekly = [
        {"week": week_start, "total": total}
        for week_start, total in sorted(weekly_counts.items())
    ]

    emotions = journals.exclude(emotion__isnull=True).values("emotion__name").annotate(total=Count("id")).order_by("-total")
    return render(request, "guru/summary.html", {
        "eligible": True,
        "student_count": student_count,
        "weekly": weekly,
        "emotions": emotions,
        "total_entries": journals.count(),
    })


@role_required(User.ROLE_COUNSELOR)
def teacher_audit(request):
    logs = AuditLog.objects.filter(actor=request.user)
    return render(request, "guru/audit.html", {"logs": logs})


# ---------------------------------------------------------------------------
# Shared CRUD konten untuk Guru BK dan Admin
# ---------------------------------------------------------------------------

@role_required(User.ROLE_COUNSELOR, User.ROLE_ADMIN)
def content_list(request, kind):
    label, model, form_class = _content_config(kind)
    items = _content_queryset(model)
    template = "guru/content_list.html" if request.user.role == User.ROLE_COUNSELOR else "admin_panel/content_list.html"
    return render(request, template, {"kind": kind, "label": label, "items": items})


@role_required(User.ROLE_COUNSELOR, User.ROLE_ADMIN)
def content_form(request, kind, pk=None):
    label, model, form_class = _content_config(kind)
    instance = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                obj = form.save()
            write_audit(request.user, "update" if instance else "create", obj)
            messages.success(request, f"{label} berhasil disimpan.")
            return redirect("dashboard:content_list", kind=kind) if request.user.role == User.ROLE_COUNSELOR else redirect("dashboard:admin_content_list", kind=kind)
        except IntegrityError:
            messages.error(request, "Data tidak dapat disimpan karena ada duplikasi atau relasi yang tidak sesuai.")
    back_url = "dashboard:content_list" if request.user.role == User.ROLE_COUNSELOR else "dashboard:admin_content_list"
    template = "guru/form.html" if request.user.role == User.ROLE_COUNSELOR else "admin_panel/form.html"
    return render(request, template, {"form": form, "page_title": ("Ubah " if instance else "Tambah ") + label, "back_url": back_url, "back_kind": kind, "kind": kind})


@role_required(User.ROLE_COUNSELOR, User.ROLE_ADMIN)
def content_delete(request, kind, pk):
    label, model, _ = _content_config(kind)
    obj = get_object_or_404(model, pk=pk)
    is_used = _content_is_in_use(obj)
    if request.method == "POST":
        if is_used:
            messages.error(request, "Konten masih dipakai oleh relasi lain. Lepaskan relasinya terlebih dahulu atau arsipkan konten.")
        else:
            write_audit(request.user, "delete", obj)
            try:
                obj.delete()
                messages.success(request, f"{label} dihapus.")
            except ProtectedError:
                messages.error(request, "Konten masih memiliki relasi dan tidak dapat dihapus.")
        return redirect("dashboard:content_list", kind=kind) if request.user.role == User.ROLE_COUNSELOR else redirect("dashboard:admin_content_list", kind=kind)
    template = "guru/confirm_delete.html" if request.user.role == User.ROLE_COUNSELOR else "admin_panel/confirm_delete.html"
    return render(request, template, {
        "object": obj,
        "kind": kind,
        "page_title": f"Hapus {label}",
        "warning": "Konten yang masih memiliki relasi tidak dapat dihapus. Kamu dapat mengarsipkannya sebagai alternatif." if is_used else "Konten akan dihapus permanen.",
        "delete_blocked": is_used,
    })


@role_required(User.ROLE_COUNSELOR, User.ROLE_ADMIN)
@require_POST
def content_archive(request, kind, pk):
    label, model, _ = _content_config(kind)
    obj = get_object_or_404(model, pk=pk)
    obj.is_published = False
    obj.save(update_fields=["is_published", "updated_at"])
    write_audit(request.user, "update", obj)
    messages.success(request, f"{label} dipindahkan ke draf/arsip.")
    return redirect("dashboard:content_list", kind=kind) if request.user.role == User.ROLE_COUNSELOR else redirect("dashboard:admin_content_list", kind=kind)


# ---------------------------------------------------------------------------
# Admin-only control panel. No view returns journal or teacher-note contents.
# ---------------------------------------------------------------------------

@role_required(User.ROLE_ADMIN)
def admin_home(request):
    setting = SiteSetting.get_solo()
    help_counts = {status: HelpRequest.objects.filter(status=status).count() for status, _ in HelpRequest.STATUS_CHOICES}
    return render(request, "admin_panel/home.html", {
        "teacher_count": User.objects.filter(role=User.ROLE_COUNSELOR).count(),
        "student_count": User.objects.filter(role=User.ROLE_STUDENT).count(),
        "active_student_count": User.objects.filter(role=User.ROLE_STUDENT, is_active=True).count(),
        "help_counts": help_counts,
        "setting": setting,
        "kinds": [(key, value[0]) for key, value in CONTENT_TYPES.items()],
    })


@role_required(User.ROLE_ADMIN)
def admin_teacher_list(request):
    teachers = User.objects.filter(role=User.ROLE_COUNSELOR).order_by("username")
    return render(request, "admin_panel/teacher_list.html", {"teachers": teachers})


@role_required(User.ROLE_ADMIN)
def admin_teacher_new(request):
    form = StaffCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        teacher = User.objects.create_user(
            username=form.cleaned_data["username"],
            password=form.cleaned_data["password"],
            role=User.ROLE_COUNSELOR,
            is_active=True,
            is_staff=False,
            must_change_password=True,
        )
        write_audit(request.user, "create", teacher)
        messages.success(request, "Akun Guru BK dibuat. Sampaikan password sementara secara aman.")
        return redirect("dashboard:admin_teacher_list")
    return render(request, "admin_panel/form.html", {"form": form, "page_title": "Buat akun Guru BK", "back_url": "dashboard:admin_teacher_list"})


@role_required(User.ROLE_ADMIN)
def admin_teacher_update(request, user_id):
    teacher = get_object_or_404(User, pk=user_id, role=User.ROLE_COUNSELOR)
    form = StaffUpdateForm(request.POST or None, teacher=teacher)
    if request.method == "POST" and form.is_valid():
        teacher.username = form.cleaned_data["username"]
        teacher.is_active = form.cleaned_data["is_active"] == "1"
        password = form.cleaned_data["password"]
        if password:
            teacher.set_password(password)
            teacher.must_change_password = True
        try:
            teacher.save()
            write_audit(request.user, "update", teacher)
            messages.success(request, "Akun Guru BK diperbarui.")
            return redirect("dashboard:admin_teacher_list")
        except IntegrityError:
            form.add_error("username", "Alias sudah digunakan.")
    return render(request, "admin_panel/teacher_form.html", {"teacher": teacher, "form": form})


@role_required(User.ROLE_ADMIN)
def admin_teacher_delete(request, user_id):
    teacher = get_object_or_404(User, pk=user_id, role=User.ROLE_COUNSELOR)
    has_students = StudentProfile.objects.filter(school_class__owner=teacher).exists()
    if request.method == "POST":
        if has_students:
            messages.error(request, "Akun tidak dapat dihapus karena masih memiliki kelas berisi siswa. Nonaktifkan akun atau pindahkan siswa terlebih dahulu.")
        else:
            write_audit(request.user, "delete", "accounts.User", teacher.pk)
            teacher.delete()
            messages.success(request, "Akun Guru BK dihapus.")
        return redirect("dashboard:admin_teacher_list")
    return render(request, "admin_panel/confirm_delete.html", {"object": teacher, "page_title": "Hapus Guru BK", "warning": "Penghapusan akun Guru BK permanen." if not has_students else "Akun masih memiliki siswa dan tidak dapat dihapus." , "delete_blocked": has_students})


def _new_temporary_password(length=16):
    """Password acak untuk akun siswa; ditampilkan hanya pada hasil pembuatan."""
    alphabet = string.ascii_letters + string.digits + "!@#$%_-"
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in value) and any(c.isupper() for c in value)
                and any(c.isdigit() for c in value) and any(c in "!@#$%_-" for c in value)):
            return value


@role_required(User.ROLE_ADMIN)
def admin_student_new(request):
    form = StudentAccountCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        temporary_password = _new_temporary_password()
        with transaction.atomic():
            student = User.objects.create_user(
                username=form.cleaned_data["username"],
                password=temporary_password,
                role=User.ROLE_STUDENT,
                is_active=True,
                must_change_password=True,
            )
            # Admin hanya menyediakan akun. Persetujuan dicatat setelah siswa sendiri setuju.
            StudentProfile.objects.create(
                user=student,
                school_class=form.cleaned_data["school_class"],
                consent_at=None,
                consent_version="",
            )
            write_audit(request.user, "create", student)
        return render(request, "admin_panel/student_created.html", {
            "student": student,
            "temporary_password": temporary_password,
        })
    return render(request, "admin_panel/student_form.html", {"form": form})


@role_required(User.ROLE_ADMIN)
def admin_student_list(request):
    profiles = StudentProfile.objects.select_related("user", "school_class").order_by("school_class__name", "user__username")
    return render(request, "admin_panel/student_list.html", {"profiles": profiles})


@role_required(User.ROLE_ADMIN)
@require_POST
def admin_student_status(request, user_id):
    student = get_object_or_404(User, pk=user_id, role=User.ROLE_STUDENT)
    student.is_active = not student.is_active
    student.save(update_fields=["is_active", "deactivated_at"])
    write_audit(request.user, "update", student)
    messages.success(request, "Status akun siswa diperbarui.")
    return redirect("dashboard:admin_student_list")


@role_required(User.ROLE_ADMIN)
def admin_student_delete(request, user_id):
    student = get_object_or_404(User, pk=user_id, role=User.ROLE_STUDENT)
    if request.method == "POST":
        write_audit(request.user, "delete", "accounts.User", student.pk)
        student.delete()
        messages.success(request, "Akun siswa beserta profil, jurnal, dan permintaan bantuannya dihapus.")
        return redirect("dashboard:admin_student_list")
    return render(request, "admin_panel/confirm_delete.html", {"object": student, "page_title": "Hapus akun siswa", "warning": "Semua data siswa akan dihapus permanen."})


@role_required(User.ROLE_ADMIN)
def admin_settings(request):
    setting = SiteSetting.get_solo()
    form = SiteSettingForm(request.POST or None, instance=setting)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", setting)
        messages.success(request, "Pengaturan situs disimpan.")
        return redirect("dashboard:admin_settings")
    return render(request, "admin_panel/form.html", {"form": form, "page_title": "Pengaturan situs", "back_url": "dashboard:admin_home"})


@role_required(User.ROLE_ADMIN)
def admin_audit(request):
    logs = AuditLog.objects.select_related("actor").all()
    action = request.GET.get("action", "")
    model_name = request.GET.get("model", "").strip()
    actor_id = request.GET.get("actor", "").strip()
    if action in {item[0] for item in AuditLog.ACTION_CHOICES}:
        logs = logs.filter(action=action)
    if model_name:
        logs = logs.filter(model__icontains=model_name)
    if actor_id.isdigit():
        logs = logs.filter(actor_id=int(actor_id))
    return render(request, "admin_panel/audit.html", {
        "logs": logs[:500],
        "action_filter": action,
        "model_filter": model_name,
        "actor_filter": actor_id,
        "actions": AuditLog.ACTION_CHOICES,
        "actors": User.objects.filter(diri_plus_audit_logs__isnull=False).distinct().order_by("username"),
    })


@role_required(User.ROLE_ADMIN)
def admin_audit_export(request):
    logs = AuditLog.objects.select_related("actor").all()
    action = request.GET.get("action", "")
    model_name = request.GET.get("model", "").strip()
    actor_id = request.GET.get("actor", "").strip()
    if action in {item[0] for item in AuditLog.ACTION_CHOICES}:
        logs = logs.filter(action=action)
    if model_name:
        logs = logs.filter(model__icontains=model_name)
    if actor_id.isdigit():
        logs = logs.filter(actor_id=int(actor_id))
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="audit-diri-plus.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Pelaku", "Aksi", "Model", "ID objek", "Waktu"])
    for log in logs.iterator():
        writer.writerow([log.actor.username if log.actor else "-", log.get_action_display(), log.model, log.object_id, log.timestamp.isoformat()])
    return response


@role_required(User.ROLE_ADMIN)
def admin_feedback(request):
    answers = FeedbackAnswer.objects.select_related("session").order_by("-submitted_at")
    return render(request, "admin_panel/feedback.html", {"answers": answers})


@role_required(User.ROLE_ADMIN)
def admin_feedback_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="umpan-balik-diri-plus.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Kode sesi", *[f"SUS {i}" for i in range(1, 11)], "Skor SUS", "Keterbacaan", "Navigasi", "Saran", "Waktu"])
    for answer in FeedbackAnswer.objects.select_related("session").iterator():
        writer.writerow([
            answer.session.code if answer.session else "-",
            *[getattr(answer, f"sus_q{i}") for i in range(1, 11)],
            answer.sus_score,
            answer.score_reading,
            answer.score_navigation,
            answer.suggestion,
            answer.submitted_at.isoformat(),
        ])
    return response


@role_required(User.ROLE_ADMIN)
def admin_feedback_delete(request, pk):
    answer = get_object_or_404(FeedbackAnswer, pk=pk)
    if request.method == "POST":
        write_audit(request.user, "delete", answer)
        answer.delete()
        messages.success(request, "Respons umpan balik dihapus.")
        return redirect("dashboard:admin_feedback")
    return render(request, "admin_panel/confirm_delete.html", {"object": answer, "page_title": "Hapus umpan balik", "warning": "Data respons akan dihapus permanen."})


@role_required(User.ROLE_ADMIN)
@require_POST
def admin_run_retention(request):
    if request.POST.get("confirm") != "yes":
        messages.error(request, "Konfirmasi penghapusan belum diberikan.")
        return redirect("dashboard:admin_home")
    try:
        call_command("purge_expired", stdout=None)
        write_audit(request.user, "delete", "retention.purge_expired", "manual")
        messages.success(request, "Pembersihan data kedaluwarsa selesai. Periksa log server untuk ringkasan jumlah.")
    except CommandError as exc:
        messages.error(request, f"Pembersihan gagal: {exc}")
    return redirect("dashboard:admin_home")


@role_required(User.ROLE_ADMIN)
def admin_class_list(request):
    classes = SchoolClass.objects.select_related("owner").annotate(total_students=Count("student_profiles"))
    return render(request, "admin_panel/class_list.html", {"classes": classes})


@role_required(User.ROLE_ADMIN)
def admin_class_update(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk)
    form = AdminSchoolClassForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", obj)
        messages.success(request, "Kelas diperbarui.")
        return redirect("dashboard:admin_class_list")
    return render(request, "admin_panel/form.html", {
        "form": form,
        "page_title": "Ubah kelas",
        "back_url": "dashboard:admin_class_list",
    })


@role_required(User.ROLE_ADMIN)
def admin_class_delete(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk)
    has_students = obj.student_profiles.exists()
    if request.method == "POST":
        if has_students:
            messages.error(request, "Kelas masih memiliki siswa sehingga tidak dapat dihapus. Nonaktifkan kelas sebagai gantinya.")
        else:
            write_audit(request.user, "delete", obj)
            obj.delete()
            messages.success(request, "Kelas dihapus.")
        return redirect("dashboard:admin_class_list")
    return render(request, "admin_panel/confirm_delete.html", {
        "object": obj,
        "page_title": "Hapus kelas",
        "warning": "Kelas masih berisi siswa dan tidak dapat dihapus." if has_students else "Kelas kosong akan dihapus permanen.",
        "delete_blocked": has_students,
    })


@role_required(User.ROLE_ADMIN)
def admin_observations(request):
    observations = TaskObservation.objects.select_related("session", "observer").order_by("-created_at")
    return render(request, "admin_panel/observations.html", {"observations": observations})


@role_required(User.ROLE_ADMIN)
def admin_observations_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="observasi-tugas-diri-plus.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Kode sesi", "Tugas", "Berhasil", "Butuh bantuan", "Durasi detik", "Catatan kendala", "Pengamat", "Waktu"])
    queryset = TaskObservation.objects.select_related("session", "observer").iterator()
    for item in queryset:
        writer.writerow([
            item.session.code,
            item.get_task_number_display(),
            "Ya" if item.completed else "Tidak",
            "Ya" if item.needed_help else "Tidak",
            item.duration_seconds or "",
            item.obstacle,
            item.observer.username if item.observer else "-",
            item.created_at.isoformat(),
        ])
    return response


@role_required(User.ROLE_ADMIN)
def admin_observation_delete(request, pk):
    item = get_object_or_404(TaskObservation.objects.select_related("session"), pk=pk)
    if request.method == "POST":
        write_audit(request.user, "delete", item)
        item.delete()
        messages.success(request, "Observasi tugas dihapus.")
        return redirect("dashboard:admin_observations")
    return render(request, "admin_panel/confirm_delete.html", {
        "object": item,
        "page_title": "Hapus observasi tugas",
        "warning": "Data observasi anonim ini akan dihapus permanen.",
    })
