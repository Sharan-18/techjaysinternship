"""URL patterns for the chat application."""

from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.IndexView.as_view(), name="home"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/results/", views.ResultsView.as_view(), name="results"),
    path("<int:thread_id>/send/", views.send_message, name="send_message"),
    path("<int:thread_id>/delete/", views.delete_chat, name="delete_chat"),
    path("signup/", views.signup, name="signup"),
    path("new/", views.new_chat, name="new_chat"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="chat/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="chat:login"),
        name="logout",
    ),
]