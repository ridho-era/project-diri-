from django.urls import path
from apps.accounts import views

app_name = "accounts"
urlpatterns = [
    path("masuk/", views.login_view, name="login"),
    # URL lama tetap ada untuk menampilkan informasi; registrasi mandiri dinonaktifkan.
    path("daftar/", views.registration_closed_view, name="register"),
    path("akun/persetujuan/", views.student_consent_view, name="consent"),
    path("keluar/", views.logout_view, name="logout"),
    path("akun/ganti-password/", views.password_change_view, name="password_change"),
    path("akun/profil/", views.profile_view, name="profile"),
]
