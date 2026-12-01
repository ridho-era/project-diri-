import time
from django.conf import settings
from django.db import DatabaseError
from django.db.models import F
from django.utils import timezone


class InactivitySessionMiddleware:
    """Akhiri sesi setelah 60 menit (siswa) atau 30 menit (staf)."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            now = time.time()
            last = request.session.get("diri_last_activity")
            timeout = 3600 if getattr(user, "role", "") == "siswa" else 1800
            if last and now - float(last) > timeout:
                from django.contrib.auth import logout
                logout(request)
            else:
                request.session["diri_last_activity"] = now
                request.session.set_expiry(timeout)
        return self.get_response(request)


class ForcePasswordChangeMiddleware:
    """Paksa akun baru mengganti password sebelum menggunakan fitur lain."""
    allowed_prefixes = ("/akun/ganti-password/", "/keluar/", "/static/", "/media/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if (user and user.is_authenticated and getattr(user, "must_change_password", False)
                and not request.path.startswith(self.allowed_prefixes)):
            from django.shortcuts import redirect
            return redirect("accounts:password_change")
        return self.get_response(request)


class PageStatMiddleware:
    """Hitung kunjungan agregat tanpa IP, user-agent, atau pengenal pengunjung."""
    ignored_prefixes = (
        "/admin", "/admin-panel/", "/guru/", "/siswa/",
        "/masuk/", "/keluar/", "/daftar/", "/akun/",
        "/static/", "/media/", "/healthz/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        secret_admin_prefix = f"/{getattr(settings, 'DJANGO_ADMIN_PATH', 'panel-darurat')}/"
        ignored = request.path.startswith(self.ignored_prefixes) or request.path.startswith(secret_admin_prefix)
        if request.method == "GET" and not ignored:
            try:
                from apps.core.models import PageStat
                from django.db import transaction
                match = getattr(request, "resolver_match", None)
                if match and match.url_name:
                    namespace = ":".join(match.namespaces) if match.namespaces else "public"
                    slug = f"{namespace}-{match.url_name}"[:120]
                else:
                    slug = "halaman-tidak-dikenal"
                with transaction.atomic():
                    item, _ = PageStat.objects.get_or_create(
                        date=timezone.localdate(), page_slug=slug, defaults={"views": 0}
                    )
                    PageStat.objects.filter(pk=item.pk).update(views=F("views") + 1)
            except DatabaseError:
                # Situs tetap dapat menampilkan halaman saat tabel statistik belum tersedia.
                pass
        return response


class BasicSecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; "
            "frame-ancestors 'none'; form-action 'self'",
        )
        response.setdefault("Referrer-Policy", "same-origin")
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return response
