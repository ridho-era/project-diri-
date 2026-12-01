import time

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.accounts.forms import AliasForm, DIRILoginForm
from apps.accounts.models import User
from apps.core.models import SiteSetting, write_audit
from apps.school.models import StudentProfile


def _dashboard_for(user):
    return user.dashboard_url


def _student_consent_pending(user):
    if user.role != User.ROLE_STUDENT:
        return False
    profile = StudentProfile.objects.filter(user=user).only("consent_at", "consent_version").first()
    if profile is None or profile.consent_at is None:
        return True
    return profile.consent_version != SiteSetting.get_solo().consent_version


def login_view(request):
    """Login tunggal pada halaman mandiri, terpisah dari beranda."""
    if request.user.is_authenticated:
        if _student_consent_pending(request.user):
            return redirect("accounts:consent")
        return redirect(_dashboard_for(request.user))

    form = DIRILoginForm(request=request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        idle_seconds = 3600 if user.role == User.ROLE_STUDENT else 1800
        request.session.set_expiry(idle_seconds)
        request.session["diri_last_activity"] = time.time()
        if _student_consent_pending(user):
            return redirect("accounts:consent")
        if user.must_change_password:
            return redirect("accounts:password_change")

        next_url = request.POST.get("next") or request.GET.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            return redirect(next_url)
        return redirect(_dashboard_for(user))
    return render(request, "accounts/login.html", {"form": form})


def registration_closed_view(request):
    """URL lama /daftar/ hanya memberi informasi; tidak membuat akun."""
    if request.user.is_authenticated:
        return redirect(_dashboard_for(request.user))
    return render(request, "accounts/registration_closed.html")


@login_required
def student_consent_view(request):
    if request.user.role != User.ROLE_STUDENT:
        return redirect(_dashboard_for(request.user))
    profile = get_object_or_404(StudentProfile, user=request.user)
    setting = SiteSetting.get_solo()
    if profile.consent_at and profile.consent_version == setting.consent_version:
        if request.user.must_change_password:
            return redirect("accounts:password_change")
        return redirect(_dashboard_for(request.user))

    if request.method == "POST":
        if request.POST.get("consent") != "yes":
            messages.error(request, "Persetujuan diperlukan untuk memakai fitur jurnal. Materi publik dan Mode Latihan tetap dapat digunakan tanpa menyimpan jurnal.")
        else:
            profile.consent_at = timezone.now()
            profile.consent_version = setting.consent_version
            profile.save(update_fields=["consent_at", "consent_version"])
            write_audit(request.user, "update", profile)
            messages.success(request, "Persetujuan penggunaan data berhasil dicatat.")
            if request.user.must_change_password:
                return redirect("accounts:password_change")
            return redirect(_dashboard_for(request.user))
    return render(request, "accounts/consent.html", {"setting": setting})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Kamu telah keluar dari akun.")
    return redirect("core:home")


@login_required
def password_change_view(request):
    form = PasswordChangeForm(user=request.user, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password", "deactivated_at"])
        write_audit(user, "update", user)
        update_session_auth_hash(request, user)
        messages.success(request, "Password berhasil diperbarui.")
        if _student_consent_pending(user):
            return redirect("accounts:consent")
        return redirect(_dashboard_for(user))
    if request.user.role == User.ROLE_COUNSELOR:
        template_name = "guru/password_change.html"
    elif request.user.role == User.ROLE_ADMIN:
        template_name = "admin_panel/password_change.html"
    elif request.user.role == User.ROLE_STUDENT:
        template_name = "siswa/password_change.html"
    else:
        template_name = "accounts/password_change.html"
    return render(request, template_name, {"form": form})


@login_required
def profile_view(request):
    """Ubah alias akun sendiri; tidak pernah menerima user_id dari URL."""
    form = AliasForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        write_audit(request.user, "update", request.user)
        messages.success(request, "Alias akun berhasil diperbarui.")
        return redirect("accounts:profile")
    if request.user.role == User.ROLE_COUNSELOR:
        template_name = "guru/profile.html"
    elif request.user.role == User.ROLE_ADMIN:
        template_name = "admin_panel/profile.html"
    elif request.user.role == User.ROLE_STUDENT:
        template_name = "siswa/profile.html"
    else:
        template_name = "accounts/profile.html"
    return render(request, template_name, {"form": form})
