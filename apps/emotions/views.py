from django.shortcuts import get_object_or_404, render

from apps.emotions.models import Emotion


def emotion_list(request):
    """
    Menampilkan semua emosi yang telah dipublikasikan.
    """

    emotions = (
        Emotion.objects
        .filter(is_published=True)
        .order_by("order", "name")
    )

    return render(
        request,
        "emotions/emotion_list.html",
        {
            "emotions": emotions,
        },
    )


def emotion_detail(request, slug):
    """
    Menampilkan detail satu emosi berdasarkan slug.

    Emosi yang belum dipublikasikan tidak dapat diakses
    melalui URL publik.
    """

    emotion = get_object_or_404(
        Emotion,
        slug=slug,
        is_published=True,
    )

    related_strategies = (
        emotion.emotion_strategies
        .select_related("strategy")
        .filter(strategy__is_published=True)
        .order_by("strategy__order", "strategy__name")
    )
    return render(
        request,
        "emotions/emotion_detail.html",
        {
            "emotion": emotion,
            "related_strategies": related_strategies,
        },
    )