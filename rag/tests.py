"""Automated tests for the RAG application."""

from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Document


class RAGTests(TestCase):
    """Test document upload, access control and question answering."""

    def setUp(self):
        """Create test users and temporary document storage."""
        self.temp_media = TemporaryDirectory()
        self.addCleanup(self.temp_media.cleanup)

        settings_override = override_settings(
            MEDIA_ROOT=self.temp_media.name
        )
        settings_override.enable()
        self.addCleanup(settings_override.disable)

        user_model = get_user_model()

        self.user = user_model.objects.create_user(
            username="raguser",
            password="TestPassword123!"
        )

        self.other_user = user_model.objects.create_user(
            username="otheruser",
            password="TestPassword123!"
        )

        self.document = Document.objects.create(
            user=self.user,
            title="Test Document",
            file="documents/test.pdf"
        )

        self.upload_url = reverse("rag:upload_document")

        self.ask_url = reverse(
            "rag:ask_document",
            args=[self.document.pk]
        )

    def test_anonymous_upload_access(self):
        """Anonymous users cannot access document uploads."""
        response = self.client.get(self.upload_url)
        self.assertEqual(response.status_code, 302)

    def test_anonymous_document_access(self):
        """Anonymous users cannot access document questions."""
        response = self.client.get(self.ask_url)
        self.assertEqual(response.status_code, 302)

    def test_authenticated_upload_page(self):
        """Authenticated users can access the upload page."""
        self.client.force_login(self.user)
        response = self.client.get(self.upload_url)
        self.assertEqual(response.status_code, 200)

    def test_document_listing_privacy(self):
        """Users can only view their own documents."""
        self.client.force_login(self.other_user)
        response = self.client.get(self.upload_url)
        self.assertNotContains(response, self.document.title)

    def test_owned_document_access(self):
        """Users can access their own documents."""
        self.client.force_login(self.user)
        response = self.client.get(self.ask_url)
        self.assertEqual(response.status_code, 200)

    def test_unauthorized_document_access(self):
        """Users cannot access another user's document."""
        self.client.force_login(self.other_user)
        response = self.client.get(self.ask_url)
        self.assertEqual(response.status_code, 404)

    @patch("rag.views.generate_rag_answer")
    def test_unauthorized_question_submission(self, mock_answer):
        """Users cannot ask questions about another user's document."""
        self.client.force_login(self.other_user)

        response = self.client.post(
            self.ask_url,
            {"question": "Summarize this document."}
        )

        self.assertEqual(response.status_code, 404)
        mock_answer.assert_not_called()

    @patch("rag.views.index_document")
    def test_pdf_upload(self, mock_index):
        """PDF uploads create and index an owned document."""
        self.client.force_login(self.user)
        mock_index.return_value = 1

        pdf_file = SimpleUploadedFile(
            "sample.pdf",
            b"%PDF-1.4 test content",
            content_type="application/pdf"
        )

        response = self.client.post(
            self.upload_url,
            {"title": "Sample PDF", "file": pdf_file}
        )

        self.assertEqual(response.status_code, 302)

        document = Document.objects.get(title="Sample PDF")
        self.assertEqual(document.user, self.user)
        mock_index.assert_called_once_with(document)

    @patch("rag.views.index_document")
    def test_invalid_file_extension(self, mock_index):
        """Non-PDF files are rejected."""
        self.client.force_login(self.user)

        invalid_file = SimpleUploadedFile(
            "sample.txt",
            b"Invalid document",
            content_type="text/plain"
        )

        response = self.client.post(
            self.upload_url,
            {"title": "Invalid File", "file": invalid_file}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Document.objects.filter(title="Invalid File").exists()
        )
        mock_index.assert_not_called()

    @patch("rag.views.index_document")
    def test_indexing_failure(self, mock_index):
        """Failed indexing removes the unsuccessful document."""
        self.client.force_login(self.user)
        mock_index.side_effect = ValueError("Invalid PDF")

        pdf_file = SimpleUploadedFile(
            "failed.pdf",
            b"%PDF-1.4 invalid content",
            content_type="application/pdf"
        )

        response = self.client.post(
            self.upload_url,
            {"title": "Failed PDF", "file": pdf_file}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Document.objects.filter(title="Failed PDF").exists()
        )
        self.assertFalse(
            list(self.temp_media_path_files())
        )

    def temp_media_path_files(self):
        """Return files remaining in temporary media storage."""
        from pathlib import Path

        return (
            path for path in Path(self.temp_media.name).rglob("*")
            if path.is_file()
        )

    @patch("rag.views.generate_rag_answer")
    def test_document_question_answering(self, mock_answer):
        """Questions generate responses for the selected document."""
        self.client.force_login(self.user)
        mock_answer.return_value = "This is a document-based answer."

        response = self.client.post(
            self.ask_url,
            {"question": "Explain this document."}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "This is a document-based answer."
        )

        mock_answer.assert_called_once_with(
            "Explain this document.",
            self.user.pk,
            self.document.pk
        )

    @patch("rag.views.generate_rag_answer")
    def test_empty_question(self, mock_answer):
        """Empty questions do not trigger AI generation."""
        self.client.force_login(self.user)

        response = self.client.post(
            self.ask_url,
            {"question": "   "}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a question.")
        mock_answer.assert_not_called()

    @patch("rag.views.generate_rag_answer")
    def test_unavailable_information(self, mock_answer):
        """Display the unavailable information response."""
        self.client.force_login(self.user)

        mock_answer.return_value = (
            "The requested information is not available in the document."
        )

        response = self.client.post(
            self.ask_url,
            {"question": "What is the weather today?"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "The requested information is not available in the document."
        )

    @patch("rag.views.generate_rag_answer")
    def test_ai_generation_failure(self, mock_answer):
        """AI generation failures are handled gracefully."""
        self.client.force_login(self.user)
        mock_answer.side_effect = ValueError("Generation failed")

        response = self.client.post(
            self.ask_url,
            {"question": "Explain this document."}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Unable to generate an answer."
        )