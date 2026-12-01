from django import forms
from django.core.exceptions import ValidationError
from apps.feedback.models import FeedbackSession, FeedbackAnswer, TaskObservation

SUS_QUESTIONS = [
    "Saya ingin menggunakan website ini kembali.",
    "Saya merasa website ini terlalu rumit.",
    "Website ini mudah digunakan.",
    "Saya membutuhkan bantuan orang lain untuk menggunakan website ini.",
    "Fitur-fitur website ini terasa saling terhubung dengan baik.",
    "Saya menemukan banyak hal yang tidak konsisten pada website ini.",
    "Sebagian besar orang akan cepat belajar menggunakan website ini.",
    "Website ini terasa membingungkan untuk digunakan.",
    "Saya merasa percaya diri saat menggunakan website ini.",
    "Saya perlu belajar banyak hal sebelum dapat menggunakan website ini.",
]


class FeedbackForm(forms.Form):
    device = forms.ChoiceField(label="Perangkat yang digunakan", choices=FeedbackSession.DEVICE_CHOICES)
    score_reading = forms.TypedChoiceField(label="Teks mudah dibaca", choices=[(i, str(i)) for i in range(1, 6)], coerce=int)
    score_navigation = forms.TypedChoiceField(label="Navigasi mudah dipahami", choices=[(i, str(i)) for i in range(1, 6)], coerce=int)
    liked = forms.CharField(label="Hal yang membantu (opsional)", required=False, widget=forms.Textarea(attrs={"rows": 2}))
    suggestion = forms.CharField(label="Saran perbaikan (opsional)", required=False, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for index, question in enumerate(SUS_QUESTIONS, start=1):
            self.fields[f"sus_q{index}"] = forms.TypedChoiceField(
                label=f"{index}. {question}",
                choices=[(i, str(i)) for i in range(1, 6)],
                coerce=int,
                widget=forms.RadioSelect,
            )
        self.order_fields(["device", *[f"sus_q{i}" for i in range(1, 11)], "score_reading", "score_navigation", "liked", "suggestion"])

    def save(self):
        session = FeedbackSession.objects.create(device=self.cleaned_data["device"])
        values = {f"sus_q{i}": self.cleaned_data[f"sus_q{i}"] for i in range(1, 11)}
        return FeedbackAnswer.objects.create(
            session=session,
            score_reading=self.cleaned_data["score_reading"],
            score_navigation=self.cleaned_data["score_navigation"],
            liked=self.cleaned_data.get("liked", ""),
            suggestion=self.cleaned_data.get("suggestion", ""),
            **values,
        )


class TaskObservationForm(forms.ModelForm):
    session_code = forms.CharField(
        label="Kode sesi sebelumnya (opsional)",
        required=False,
        max_length=20,
        help_text="Kosongkan untuk memulai sesi anonim baru. Gunakan kode yang tampil setelah observasi pertama untuk mengelompokkan tugas berikutnya.",
    )

    class Meta:
        model = TaskObservation
        fields = ["task_number", "completed", "needed_help", "duration_seconds", "obstacle"]
        labels = {"completed": "Berhasil", "needed_help": "Membutuhkan bantuan", "obstacle": "Catatan kendala (tanpa nama)"}
        widgets = {"obstacle": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, observer=None, **kwargs):
        self.observer = observer
        super().__init__(*args, **kwargs)

    def clean_session_code(self):
        return self.cleaned_data.get("session_code", "").strip().upper()

    def clean(self):
        cleaned = super().clean()
        code = cleaned.get("session_code")
        task_number = cleaned.get("task_number")
        if code and self.observer and task_number:
            from apps.feedback.models import FeedbackSession
            session = FeedbackSession.objects.filter(
                code=code,
                task_observations__observer=self.observer,
            ).distinct().first()
            if session and session.task_observations.filter(task_number=task_number).exists():
                self.add_error("task_number", "Tugas ini sudah dicatat pada sesi tersebut.")
            elif not session:
                self.add_error("session_code", "Kode sesi tidak ditemukan pada observasi yang kamu catat.")
        return cleaned
