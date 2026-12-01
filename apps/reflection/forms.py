from django import forms
from django.core.validators import MaxLengthValidator

from apps.reflection.models import HelpRequest, JournalEntry


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ["entry_date", "situation", "emotion", "intensity", "need", "chosen_strategy", "note"]
        labels = {
            "entry_date": "Tanggal",
            "situation": "Situasi",
            "emotion": "Emosi",
            "intensity": "Intensitas (1–5, opsional)",
            "need": "Kebutuhan",
            "chosen_strategy": "Respons / strategi yang dipilih",
            "note": "Catatan pribadi",
        }
        widgets = {
            "entry_date": forms.DateInput(attrs={"type": "date"}),
            "situation": forms.Textarea(attrs={"rows": 3}),
            "need": forms.Textarea(attrs={"rows": 3}),
            "note": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["emotion"].required = False
        self.fields["chosen_strategy"].required = False
        self.fields["intensity"].required = False
        self.fields["situation"].required = False
        self.fields["need"].required = False
        self.fields["note"].required = False
        self.fields["emotion"].queryset = self.fields["emotion"].queryset.filter(is_published=True)
        self.fields["chosen_strategy"].queryset = self.fields["chosen_strategy"].queryset.filter(is_published=True)
        self.fields["note"].help_text = "Jangan tulis nama lengkap atau rincian pribadi orang lain. Catatan dienkripsi saat disimpan."


class HelpRequestForm(forms.ModelForm):
    class Meta:
        model = HelpRequest
        fields = ["message", "preferred_time"]
        labels = {"message": "Pesan singkat (opsional)", "preferred_time": "Waktu yang diinginkan"}
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4, "maxlength": 500}),
            "preferred_time": forms.TextInput(attrs={"placeholder": "Contoh: saat istirahat kedua"}),
        }

    def clean_message(self):
        return self.cleaned_data.get("message", "").strip()
