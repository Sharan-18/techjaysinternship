"""Views for displaying chat threads and handling messages."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import generic
from django.views.decorators.http import require_POST
from .models import ChatThread
from .services import generate_ai_response


class IndexView(LoginRequiredMixin, generic.ListView):
    """Display chat threads belonging to the logged-in user."""

    template_name = "chat/index.html"
    context_object_name = "latest_thread_list"

    def get_queryset(self):
        """Return conversations belonging to the logged-in user."""

        return ChatThread.objects.filter(
            user=self.request.user
        ).order_by("-created_at")


class DetailView(LoginRequiredMixin, generic.DetailView):
    """Display a chat thread owned by the logged-in user."""

    model = ChatThread
    template_name = "chat/detail.html"
    context_object_name = "thread"

    def get_queryset(self):
        """Restrict conversation access to its owner."""
        return ChatThread.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        """Include the user's chat history in the context."""
        context = super().get_context_data(**kwargs)

        context["latest_thread_list"] = (
            ChatThread.objects.filter(user=self.request.user)
            .order_by("-created_at")
        )

        return context


class ResultsView(LoginRequiredMixin, generic.DetailView):
    """Display the summary of a chat thread owned by the user."""

    model = ChatThread
    template_name = "chat/results.html"
    context_object_name = "thread"

    def get_queryset(self):
        """Restrict chat summary access to its owner."""

        return ChatThread.objects.filter(user=self.request.user)


@login_required
@require_POST
def send_message(request, thread_id):
    """Validate, generate and save chat messages."""

    thread = get_object_or_404(
        ChatThread,
        pk=thread_id,
        user=request.user,
    )

    message = request.POST.get("message", "").strip()

    if not message:
        messages.error(request, "Please enter a message.")
        return redirect("chat:detail", pk=thread.pk)

    if not thread.message_set.exists():
        thread.title = message[:50]
        thread.save(update_fields=["title"])

    thread.message_set.create(
        role="user",
        content=message,
    )

    chat_messages = thread.message_set.order_by("-created_at", "-id")[:20]
    chat_messages = list(reversed(chat_messages))
    ai_response = generate_ai_response(chat_messages)

    if not ai_response:
        messages.error(
            request,
            "AI is temporarily unavailable. Please try again.",
        )
        return redirect("chat:detail", pk=thread.pk)

    thread.message_set.create(
        role="assistant",
        content=ai_response,
    )

    return HttpResponseRedirect(
        reverse("chat:detail", args=(thread.id,))
    )


def signup(request):
    """Register a new user account."""

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("chat:login")
    else:
        form = UserCreationForm()

    return render(request, "chat/signup.html", {"form": form})


@login_required
@require_POST
def new_chat(request):
    """Create a new chat thread for the logged-in user."""

    thread = ChatThread.objects.create(
        user=request.user,
        title="New Chat",
    )

    return redirect("chat:detail", pk=thread.pk)


@login_required
@require_POST
def delete_chat(request, thread_id):
    """Delete a chat thread owned by the logged-in user."""

    thread = get_object_or_404(
        ChatThread,
        pk=thread_id,
        user=request.user,
    )

    thread.delete()

    return redirect("chat:home")