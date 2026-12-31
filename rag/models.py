"""Database models for the RAG application."""

from django.conf import settings
from django.db import models


class Document(models.Model):
    """Represent a document uploaded by a user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="documents/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the document title."""
        return self.title