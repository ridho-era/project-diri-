from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.rbac import role_required
from apps.core.models import SiteSetting, write_audit
from apps.feedback.forms import FeedbackForm, TaskObservationForm
from apps.feedback.models import FeedbackSession, TaskObservation


def feedback_page(request):
    setting = SiteSetting.get_solo()
    if not setting.feedback_enabled:
        raise Http404
    form = FeedbackForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        answer = form.save()
        messages.success(request, f"Terima kasih. Respons anonim berhasil direkam dengan kode {answer.session.code}.")
        return redirect("feedback:thanks")
    return render(request, "feedback/form.html", {"form": form})


def feedback_thanks(request):
    setting = SiteSetting.get_solo()
    if not setting.feedback_enabled:
        raise Http404
    return render(request, "feedback/thanks.html")


@role_required(User.ROLE_COUNSELOR)
def observation_list(request):
    observations = TaskObservation.objects.filter(observer=request.user).select_related("session").order_by("-created_at")
    return render(request, "guru/observation_list.html", {"observations": observations})


@role_required(User.ROLE_COUNSELOR)
def observation_new(request):
    form = TaskObservationForm(request.POST or None, observer=request.user)
    if request.method == "POST" and form.is_valid():
        session_code = form.cleaned_data.get("session_code", "")
        if session_code:
            session = FeedbackSession.objects.filter(
                code=session_code,
                task_observations__observer=request.user,
            ).distinct().get()
        else:
            session = FeedbackSession.objects.create(device=FeedbackSession.DEVICE_PHONE)
        item = form.save(commit=False)
        item.session = session
        item.observer = request.user
        item.save()
        write_audit(request.user, "create", item)
        messages.success(request, f"Observasi disimpan. Kode sesi anonim: {session.code}. Catat kode ini untuk tugas berikutnya dalam sesi yang sama.")
        return redirect("feedback:observation_list")
    return render(request, "guru/form.html", {"form": form, "page_title": "Catat observasi tugas", "back_url": "feedback:observation_list"})


app_name = "feedback"
