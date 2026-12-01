from django.urls import path

from apps.emotions import views


app_name = "emotions"


urlpatterns = [
    path(
        "",
        views.emotion_list,
        name="list"
    ),

    path(
        "<slug:slug>/",
        views.emotion_detail,
        name="detail"
    ),
]