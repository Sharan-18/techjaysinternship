"""Forms for uploading documents."""

from django import forms
from .models import Document


class DocumentUploadForm(forms.ModelForm):
    """Validate and handle PDF document uploads."""

    class Meta:
        """Configure the document upload form."""

        model = Document
        fields = ["title", "file"]

    def clean_file(self):
        """Validate the uploaded PDF file."""
        file = self.cleaned_data["file"]

        if not file.name.lower().endswith(".pdf"):
            raise forms.ValidationError(
                "Only PDF files are allowed."
            )

        if file.size > 10 * 1024 * 1024:
            raise forms.ValidationError(
                "File size must not exceed 10 MB."
            )

        return file