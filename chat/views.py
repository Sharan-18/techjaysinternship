
"""Views for displaying chat threads and handling messages."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import generic
from django.views.decorators.http import require_POST
from .models import ChatThread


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
    """Validate and save a user message to a chat thread."""

    thread = get_object_or_404(
        ChatThread,
        pk=thread_id,
        user=request.user,
    )

    message = request.POST.get("message", "").strip()

    if not message:
        return render(
            request,
            "chat/detail.html",
            {
                "thread": thread,
                "error_message": "Please enter a message.",
            },
        )

    if not thread.message_set.exists():
        thread.title = message[:50]
        thread.save(update_fields=["title"])

    thread.message_set.create(
        role="user",
        content=message,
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

