from django.shortcuts import get_object_or_404, render
from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from apps.core.models import BKContact, EmergencyResource, PageContent, SiteSetting
from apps.emotions.models import Emotion


def home(request):
    featured_emotions = Emotion.objects.filter(is_published=True).order_by("order", "name")[:4]
    setting = SiteSetting.get_solo()
    return render(request, "core/home.html", {
        "featured_emotions": featured_emotions,
        "school_name": setting.school_name,
    })


def page_detail(request, slug):
    page = get_object_or_404(PageContent, page_slug=slug, is_published=True)
    return render(request, "core/page_detail.html", {"page": page})


def help_page(request):
    contacts = BKContact.objects.filter(is_published=True).order_by("order", "service_name")
    resources = EmergencyResource.objects.filter(is_published=True, verified_at__isnull=False).order_by("order", "title")
    return render(request, "core/help.html", {
        "contacts": contacts,
        "resources": resources,
        "has_verified_contact": contacts.exclude(is_placeholder=True).exists(),
    })


def custom_404(request, exception):
    return render(request, "404.html", status=404)


def custom_500(request):
    return render(request, "500.html", status=500)


@require_GET
def health_check(request):
    """Endpoint readiness Railway; tidak mengungkap detail database ke publik."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"}, status=200)
