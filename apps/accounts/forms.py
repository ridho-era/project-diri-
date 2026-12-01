from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from apps.accounts.models import User


class DIRILoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Alias / nama akun",
        max_length=150,
        widget=forms.TextInput(attrs={
            "class": "form-control auth-input",
            "placeholder": "Masukkan alias akun",
            "autocomplete": "username",
            "autocapitalize": "none",
            "spellcheck": "false",
            "autofocus": True,
        }),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control auth-input",
            "placeholder": "Masukkan password",
            "autocomplete": "current-password",
        }),
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)


class AliasForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username"]
        labels = {"username": "Alias"}

    def clean_username(self):
        alias = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=alias).exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Alias tersebut sudah digunakan.")
        return alias


class TemporaryUserForm(forms.Form):
    username = forms.CharField(label="Alias akun", max_length=150)
    password = forms.CharField(label="Password sementara", widget=forms.PasswordInput)

    def clean_username(self):
        alias = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=alias).exists():
            raise ValidationError("Alias telah digunakan.")
        return alias

    def clean_password(self):
        password = self.cleaned_data["password"]
        if len(password) < 8:
            raise ValidationError("Password minimal 8 karakter.")
        return password
