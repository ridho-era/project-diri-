from django.urls import path
from apps.core import views

app_name = "core"
urlpatterns = [
    path("healthz/", views.health_check, name="health"),
    path("", views.home, name="home"),
    path("halaman/<slug:slug>/", views.page_detail, name="page_detail"),
    path("bantuan/", views.help_page, name="help"),
]
