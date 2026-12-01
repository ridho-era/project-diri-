from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import User
from apps.reflection.models import PauseStep, ReflectionQuestion, Strategy

REFLECTION_STAGES = [
    {"key": "situation", "label": "Situasi", "description": "Perhatikan situasi yang ingin kamu pahami."},
    {"key": "emotion", "label": "Emosi dan kekuatan", "description": "Kenali perasaanmu dan hal yang dapat membantumu."},
    {"key": "need", "label": "Kebutuhan", "description": "Pikirkan hal yang mungkin kamu butuhkan sekarang."},
    {"key": "response", "label": "Respons", "description": "Pertimbangkan langkah yang dapat kamu pilih dengan aman."},
]


def pause_page(request):
    steps = PauseStep.objects.filter(is_published=True).order_by("order", "id")
    return render(request, "reflection/pause.html", {"steps": steps})


def reflection_page(request):
    published_questions = ReflectionQuestion.objects.filter(is_published=True).order_by("order", "stage", "id")
    question_groups = []
    for stage in REFLECTION_STAGES:
        questions = [q for q in published_questions if q.stage == stage["key"]]
        question_groups.append({**stage, "questions": questions})
    is_student = bool(request.user.is_authenticated and request.user.role == User.ROLE_STUDENT)
    return render(request, "reflection/reflection.html", {
        "question_groups": question_groups,
        "is_student": is_student,
        "journal_mode": is_student,
        "today": timezone.localdate().isoformat(),
    })


def strategy_page(request):
    strategies = list(Strategy.objects.filter(is_published=True).order_by("order", "name"))
    strategy_data = [
        {
            "id": item.pk,
            "name": item.display_title,
            "summary": item.display_description,
            "steps": item.steps if isinstance(item.steps, list) else [],
        }
        for item in strategies
    ]
    return render(request, "reflection/strategies.html", {
        "strategies": strategies,
        "strategy_data": strategy_data,
    })
