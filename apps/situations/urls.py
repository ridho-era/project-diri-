from django.urls import path

from apps.situations import views


app_name = "situations"


urlpatterns = [
    path(
        "",
        views.situation_list,
        name="list"
    ),

    path(
        "<int:pk>/",
        views.situation_detail,
        name="detail"
    ),
]