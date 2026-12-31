"""Views for the RAG application."""

import logging

import httpx
from google.genai import errors
from pypdf.errors import PdfReadError

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DocumentUploadForm
from .models import Document
from .services import generate_rag_answer, index_document


logger = logging.getLogger(__name__)


@login_required
def upload_document(request):
    """Handle document uploads for authenticated users."""

    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES)

        if form.is_valid():
            document = form.save(commit=False)
            document.user = request.user
            document.save()

            try:
                index_document(document)

            except (
                ValueError,
                PdfReadError,
                errors.APIError,
                httpx.RequestError,
                KeyError,
            ):
                logger.warning("Document indexing failed.")

                document.file.delete(save=False)
                document.delete()

                form.add_error(
                    "file",
                    "Unable to process the document. "
                    "Please upload a readable PDF.",
                )

            else:
                return redirect("rag:upload_document")
    else:
        form = DocumentUploadForm()

    documents = Document.objects.filter(
        user=request.user
    ).order_by("-uploaded_at")

    return render(
        request,
        "rag/upload.html",
        {"form": form, "documents": documents},
    )


@login_required
def ask_document(request, document_id):
    """Answer questions about a document owned by the user."""

    document = get_object_or_404(
        Document,
        pk=document_id,
        user=request.user,
    )

    question = ""
    answer = ""

    if request.method == "POST":
        question = request.POST.get("question", "").strip()

        if not question:
            answer = "Please enter a question."
        else:
            try:
                answer = generate_rag_answer(
                    question,
                    request.user.id,
                    document.id,
                )
            except (
                errors.APIError,
                httpx.RequestError,
                KeyError,
                ValueError,
            ):
                logger.warning("RAG answer generation failed.")
                answer = "Unable to generate an answer. Please try again."

    return render(
        request,
        "rag/ask.html",
        {
            "document": document,
            "question": question,
            "answer": answer,
        },
    )