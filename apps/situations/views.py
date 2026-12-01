from django.shortcuts import get_object_or_404, render

from apps.situations.models import SituationCard


def situation_list(request):
    """
    Menampilkan daftar kartu situasi yang dipublikasikan.
    """

    situations = (
        SituationCard.objects
        .filter(is_published=True)
        .order_by("order", "id")
    )

    return render(
        request,
        "situations/situation_list.html",
        {
            "situations": situations,
        }
    )


def situation_detail(request, pk):
    """
    Menampilkan satu kartu situasi.

    Pilihan emosi siswa tidak diterima melalui request.
    """

    situation = get_object_or_404(
        SituationCard,
        pk=pk,
        is_published=True,
    )

    emotions = (
        situation.emotions
        .filter(is_published=True)
        .order_by("order", "name")
    )

    published_situations = list(
        SituationCard.objects
        .filter(is_published=True)
        .order_by("order", "id")
    )

    current_index = next(
        (
            index
            for index, item in enumerate(published_situations)
            if item.pk == situation.pk
        ),
        -1,
    )

    previous_situation = None
    next_situation = None

    if current_index > 0:
        previous_situation = published_situations[
            current_index - 1
        ]

    if (
        current_index >= 0
        and current_index < len(published_situations) - 1
    ):
        next_situation = published_situations[
            current_index + 1
        ]

    return render(
        request,
        "situations/situation_detail.html",
        {
            "situation": situation,
            "emotions": emotions,
            "previous_situation": previous_situation,
            "next_situation": next_situation,
            "total_situations": len(published_situations),
            "current_number": current_index + 1,
        }
    )