from django.urls import path
from apps.feedback import views

app_name = "feedback"
urlpatterns = [
    path("umpan-balik/", views.feedback_page, name="form"),
    path("umpan-balik/terima-kasih/", views.feedback_thanks, name="thanks"),
    path("guru/observasi/", views.observation_list, name="observation_list"),
    path("guru/observasi/baru/", views.observation_new, name="observation_new"),
]
