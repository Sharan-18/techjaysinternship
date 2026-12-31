"""URL configuration for the RAG application."""

from django.urls import path
from . import views

app_name = "rag"

urlpatterns = [
    path("upload/", views.upload_document, name="upload_document"),
    path(
        "document/<int:document_id>/",
        views.ask_document,
        name="ask_document",
    ),
]