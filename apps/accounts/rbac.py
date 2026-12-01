from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.utils.decorators import method_decorator
from django.views import View


def role_required(*allowed_roles):
    """Batasi view berdasarkan role dan sembunyikan resource dengan 404."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role not in allowed_roles:
                raise Http404
            if request.user.must_change_password:
                from django.shortcuts import redirect
                return redirect("accounts:password_change")
            if request.user.role == "siswa":
                from apps.school.models import StudentProfile
                from apps.core.models import SiteSetting
                profile = StudentProfile.objects.filter(user=request.user).only("consent_at", "consent_version").first()
                if profile is None:
                    raise Http404
                current_version = SiteSetting.get_solo().consent_version
                if profile.consent_at is None or profile.consent_version != current_version:
                    from django.shortcuts import redirect
                    return redirect("accounts:consent")
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator


class RoleRequiredMixin(View):
    allowed_roles = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if request.user.role not in self.allowed_roles:
            raise Http404
        if request.user.must_change_password:
            from django.shortcuts import redirect
            return redirect("accounts:password_change")
        if request.user.role == "siswa":
            from apps.school.models import StudentProfile
            from apps.core.models import SiteSetting
            profile = StudentProfile.objects.filter(user=request.user).only("consent_at", "consent_version").first()
            if profile is None:
                raise Http404
            current_version = SiteSetting.get_solo().consent_version
            if profile.consent_at is None or profile.consent_version != current_version:
                from django.shortcuts import redirect
                return redirect("accounts:consent")
        return super().dispatch(request, *args, **kwargs)


class OwnerQuerysetMixin:
    """Mixin untuk selalu memfilter objek berdasarkan pemilik/kelas."""
    owner_filter = None

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.owner_filter:
            raise ImproperlyConfigured("owner_filter wajib ditentukan.")
        return queryset.filter(**{self.owner_filter: self.request.user})


# Import lokal agar tidak memicu ketergantungan saat modul diimpor.
from django.core.exceptions import ImproperlyConfigured  # noqa: E402
