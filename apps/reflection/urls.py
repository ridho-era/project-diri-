from django.urls import path
from apps.reflection import views

app_name = "reflection"
urlpatterns = [
    path("jeda/", views.pause_page, name="pause"),
    path("refleksi/", views.reflection_page, name="reflection"),
    path("strategi/", views.strategy_page, name="strategies"),
]
