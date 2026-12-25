"""Views for displaying chat threads and handling messages."""

from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import generic
from django.views.decorators.http import require_POST
from .models import ChatThread


class IndexView(generic.ListView):
    """Display the five most recently created chat threads."""

    template_name = "chat/index.html"
    context_object_name = "latest_thread_list"

    def get_queryset(self):
        return ChatThread.objects.order_by("-created_at")[:5]


class DetailView(generic.DetailView):
    """Display a chat thread and its messages."""

    model = ChatThread
    template_name = "chat/detail.html"
    context_object_name = "thread"


class ResultsView(generic.DetailView):
    """Display the summary of a chat thread."""

    model = ChatThread
    template_name = "chat/results.html"
    context_object_name = "thread"


@require_POST
def send_message(request, thread_id):
    """Validate and save a user message to a chat thread."""

    thread = get_object_or_404(ChatThread, pk=thread_id)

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

    thread.message_set.create(
        role="user",
        content=message,
    )

    return HttpResponseRedirect(
        reverse("chat:detail", args=(thread.id,))
    )
