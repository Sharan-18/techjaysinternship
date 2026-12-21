from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.home, name="home"),
    path("<int:thread_id>/", views.detail, name="detail"),
    path("<int:thread_id>/results/", views.results, name="results"),
    path("<int:thread_id>/send/", views.send_message, name="send_message"),
]