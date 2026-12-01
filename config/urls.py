from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path(f"{settings.DJANGO_ADMIN_PATH}/", admin.site.urls),
    path("", include("apps.accounts.urls")),
    path("", include("apps.dashboard.urls")),
    path("", include("apps.feedback.urls")),
    path("kartu-situasi/", include("apps.situations.urls")),
    path("kenali-emosi/", include("apps.emotions.urls")),
    path("", include("apps.reflection.urls")),
    path("", include("apps.core.urls")),
]

handler404 = "apps.core.views.custom_404"
handler500 = "apps.core.views.custom_500"
