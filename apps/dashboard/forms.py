from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

from apps.accounts.models import User
from apps.core.models import BKContact, EmergencyResource, PageContent, SiteSetting
from apps.emotions.models import Emotion, EmotionStrategy
from apps.reflection.models import HelpRequest, PauseStep, ReflectionQuestion, Strategy
from apps.school.models import SchoolClass
from apps.situations.models import SituationCard, SituationEmotion


class SchoolClassForm(forms.ModelForm):
    class Meta:
        model = SchoolClass
        fields = ["name", "school_year", "is_active"]
        labels = {"name": "Nama kelas", "school_year": "Tahun ajaran", "is_active": "Kelas aktif"}




class AdminSchoolClassForm(forms.ModelForm):
    class Meta:
        model = SchoolClass
        fields = ["name", "school_year", "owner", "is_active", "join_enabled"]
        labels = {
            "name": "Nama kelas",
            "school_year": "Tahun ajaran",
            "owner": "Guru BK pemilik",
            "is_active": "Kelas aktif",
            "join_enabled": "Kode gabung aktif",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["owner"].queryset = User.objects.filter(role=User.ROLE_COUNSELOR, is_active=True).order_by("username")


class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = ["school_name", "consent_text", "consent_version", "journal_retention_days", "feedback_enabled", "admin_contact_name", "admin_contact_email"]
        widgets = {"consent_text": forms.Textarea(attrs={"rows": 5})}


class StaffCreateForm(forms.Form):
    username = forms.CharField(label="Alias akun Guru BK", max_length=150)
    password = forms.CharField(label="Password sementara", widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("Alias sudah digunakan.")
        return username

    def clean_password(self):
        value = self.cleaned_data["password"]
        if len(value) < 8:
            raise ValidationError("Password minimal 8 karakter.")
        validate_password(value)
        return value


class StudentAccountCreateForm(forms.Form):
    username = forms.CharField(
        label="Alias akun siswa",
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "off"}),
    )
    school_class = forms.ModelChoiceField(
        label="Kelas siswa",
        queryset=SchoolClass.objects.none(),
        empty_label="Pilih kelas",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["school_class"].queryset = SchoolClass.objects.filter(
            is_active=True, owner__is_active=True
        ).select_related("owner").order_by("school_year", "name")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if not username:
            raise ValidationError("Alias siswa wajib diisi.")
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("Alias sudah digunakan. Pilih alias lain.")
        return username

    def clean_school_class(self):
        school_class = self.cleaned_data["school_class"]
        if not school_class.is_active or not school_class.owner.is_active:
            raise ValidationError("Pilih kelas aktif dengan Guru BK yang masih aktif.")
        return school_class


class StaffUpdateForm(forms.Form):
    username = forms.CharField(label="Alias akun Guru BK", max_length=150)
    is_active = forms.ChoiceField(
        label="Status akun",
        choices=(("1", "Aktif"), ("0", "Nonaktif")),
    )
    password = forms.CharField(
        label="Password baru (opsional)",
        required=False,
        widget=forms.PasswordInput,
        help_text="Bila diisi, Guru BK wajib menggantinya saat masuk berikutnya.",
    )

    def __init__(self, *args, teacher, **kwargs):
        self.teacher = teacher
        super().__init__(*args, **kwargs)
        self.fields["username"].initial = teacher.username
        self.fields["is_active"].initial = "1" if teacher.is_active else "0"

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if not username:
            raise ValidationError("Alias wajib diisi.")
        if User.objects.filter(username__iexact=username).exclude(pk=self.teacher.pk).exists():
            raise ValidationError("Alias sudah digunakan.")
        return username

    def clean_password(self):
        password = self.cleaned_data.get("password", "")
        if password:
            if len(password) < 8:
                raise ValidationError("Password minimal 8 karakter.")
            validate_password(password, user=self.teacher)
        return password


class TeacherHelpUpdateForm(forms.Form):
    status = forms.ChoiceField(label="Status", choices=HelpRequest.STATUS_CHOICES)
    teacher_note = forms.CharField(
        label="Catatan tindak lanjut internal (terenkripsi; tidak terbaca Admin)",
        required=False,
        max_length=5000,
        widget=forms.Textarea(attrs={"rows": 5, "maxlength": 5000}),
    )


class EmotionContentForm(forms.ModelForm):
    color = forms.RegexField(
        regex=r"^#[0-9A-Fa-f]{6}$",
        required=False,
        label="Warna (HEX)",
        error_messages={"invalid": "Gunakan format HEX, contoh #14584F."},
    )
    strategies = forms.ModelMultipleChoiceField(
        queryset=Strategy.objects.all().order_by("order", "name"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Strategi terkait (tautan materi, bukan rekomendasi otomatis)",
    )

    class Meta:
        model = Emotion
        fields = ["name", "slug", "description", "common_signs", "example", "color", "icon", "nuance_note", "is_published", "order"]
        labels = {"example": "Contoh", "color": "Warna (HEX)", "nuance_note": "Catatan perbedaan pengalaman"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "common_signs": forms.Textarea(attrs={"rows": 3}), "example": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            if not self.is_bound:
                self.initial.setdefault("example", self.instance.sample_expression)
                self.initial.setdefault("color", self.instance.color_hex)
            self.fields["strategies"].initial = Strategy.objects.filter(
                emotion_strategies__emotion=self.instance
            ).order_by("order", "name")

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.sample_expression = obj.example
        obj.color_hex = obj.color
        if commit:
            obj.save()
            EmotionStrategy.objects.filter(emotion=obj).delete()
            EmotionStrategy.objects.bulk_create([
                EmotionStrategy(emotion=obj, strategy=strategy)
                for strategy in self.cleaned_data.get("strategies", [])
            ])
        return obj


class SituationContentForm(forms.ModelForm):
    emotions = forms.ModelMultipleChoiceField(
        queryset=Emotion.objects.all().order_by("order", "name"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Pilihan emosi yang mungkin",
    )

    class Meta:
        model = SituationCard
        fields = ["title", "slug", "description", "category", "educational_note", "is_published", "order"]
        labels = {"description": "Situasi", "educational_note": "Umpan balik edukatif"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "educational_note": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["emotions"].initial = self.instance.emotions.all()
        self.fields["emotions"].queryset = Emotion.objects.filter(is_published=True).order_by("order", "name")

    def save(self, commit=True):
        obj = super().save(commit=commit)
        if commit:
            SituationEmotion.objects.filter(situation=obj).delete()
            SituationEmotion.objects.bulk_create([
                SituationEmotion(situation=obj, emotion=emotion, educational_note=obj.educational_note)
                for emotion in self.cleaned_data.get("emotions", [])
            ])
        return obj


class StrategyContentForm(forms.ModelForm):
    category = forms.ChoiceField(choices=Strategy.TYPE_CHOICES, label="Kategori")
    steps = forms.JSONField(required=False, initial=list, label="Langkah-langkah (format JSON)", widget=forms.Textarea(attrs={"rows": 5}))

    class Meta:
        model = Strategy
        fields = ["title", "slug", "description", "category", "safety_note", "steps", "is_published", "order"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "safety_note": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and not self.is_bound:
            self.initial.setdefault("title", self.instance.title or self.instance.name)
            self.initial.setdefault("description", self.instance.description or self.instance.summary)
            self.initial.setdefault("category", self.instance.category or self.instance.kind)

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.name = obj.title
        obj.summary = obj.description
        obj.kind = obj.category
        if commit:
            obj.save()
            self.save_m2m()
        return obj


class ReflectionQuestionContentForm(forms.ModelForm):
    STEP_CHOICES = [(1, "1 — Situasi"), (2, "2 — Emosi dan kekuatan"), (3, "3 — Kebutuhan"), (4, "4 — Respons")]
    step_no = forms.TypedChoiceField(choices=STEP_CHOICES, coerce=int, label="Langkah")

    class Meta:
        model = ReflectionQuestion
        fields = ["step_no", "prompt", "helper_text", "is_skippable", "is_published", "order"]
        labels = {"prompt": "Pertanyaan", "helper_text": "Teks bantuan", "is_skippable": "Boleh dilewati"}
        widgets = {"prompt": forms.Textarea(attrs={"rows": 3}), "helper_text": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and not self.is_bound:
            self.initial["step_no"] = {"situation": 1, "emotion": 2, "need": 3, "response": 4}.get(self.instance.stage, self.instance.step_no)
            self.initial.setdefault("prompt", self.instance.prompt or self.instance.text)
            self.initial.setdefault("helper_text", self.instance.helper_text or self.instance.hint)

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.stage = {1: "situation", 2: "emotion", 3: "need", 4: "response"}[int(self.cleaned_data["step_no"])]
        obj.text = obj.prompt
        obj.hint = obj.helper_text
        obj.is_optional = obj.is_skippable
        if commit:
            obj.save()
            self.save_m2m()
        return obj


class PauseStepContentForm(forms.ModelForm):
    class Meta:
        model = PauseStep
        fields = ["title", "instruction", "duration_seconds", "is_published", "order"]
        widgets = {"instruction": forms.Textarea(attrs={"rows": 4})}


class BKContactContentForm(forms.ModelForm):
    class Meta:
        model = BKContact
        fields = ["service_name", "description", "phone", "email", "location", "service_hours", "is_placeholder", "is_published", "order"]
        labels = {"service_name": "Label / nama layanan", "is_placeholder": "Belum diverifikasi (placeholder)"}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def clean(self):
        cleaned = super().clean()
        is_placeholder = cleaned.get("is_placeholder")
        is_published = cleaned.get("is_published")
        has_contact = any(cleaned.get(field) for field in ("phone", "whatsapp", "email", "location"))
        if is_published and not is_placeholder and not has_contact:
            raise ValidationError("Kontak resmi harus memiliki minimal satu saluran kontak/lokasi atau tetap ditandai sebagai placeholder.")
        return cleaned


class EmergencyResourceContentForm(forms.ModelForm):
    class Meta:
        model = EmergencyResource
        fields = ["title", "description", "contact_phone", "website_url", "availability", "guidance", "verified_at", "is_published", "order"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3}), "guidance": forms.Textarea(attrs={"rows": 3}), "verified_at": forms.DateInput(attrs={"type": "date"})}

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("is_published"):
            if not cleaned.get("verified_at"):
                self.add_error("verified_at", "Rujukan harus diverifikasi sebelum dipublikasikan.")
            if not (cleaned.get("contact_phone") or cleaned.get("website_url")):
                raise ValidationError("Tambahkan kontak resmi atau alamat website sumber bantuan sebelum menerbitkan.")
        return cleaned


class PageContentForm(forms.ModelForm):
    class Meta:
        model = PageContent
        fields = ["page_slug", "title", "summary", "body", "is_published", "order"]
        labels = {"page_slug": "Slug halaman", "body": "Isi halaman"}
        widgets = {"body": forms.Textarea(attrs={"rows": 8})}


CONTENT_TYPES = {
    "emosi": ("Emosi", Emotion, EmotionContentForm),
    "situasi": ("Kartu Situasi", SituationCard, SituationContentForm),
    "strategi": ("Strategi", Strategy, StrategyContentForm),
    "jeda": ("Langkah Jeda", PauseStep, PauseStepContentForm),
    "pertanyaan": ("Pertanyaan Refleksi", ReflectionQuestion, ReflectionQuestionContentForm),
    "kontak-bk": ("Kontak BK", BKContact, BKContactContentForm),
    "rujukan-darurat": ("Rujukan Darurat", EmergencyResource, EmergencyResourceContentForm),
    "halaman": ("Halaman Statis", PageContent, PageContentForm),
}
