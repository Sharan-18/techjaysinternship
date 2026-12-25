"""URL patterns for the chat application."""

from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.IndexView.as_view(), name="home"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/results/", views.ResultsView.as_view(), name="results"),
    path("<int:thread_id>/send/", views.send_message, name="send_message"),
]
