from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from .models import ChatThread


def home(request):
    latest_thread_list = ChatThread.objects.order_by("-created_at")[:5]

    context = {
        "latest_thread_list": latest_thread_list,
    }

    return render(request, "chat/index.html", context)


def detail(request, thread_id):
    thread = get_object_or_404(ChatThread, pk=thread_id)

    return render(request, "chat/detail.html", {"thread": thread})


def results(request, thread_id):
    return HttpResponse(f"Results of chat thread {thread_id}")


def send_message(request, thread_id):
    return HttpResponse(f"Sending message to thread {thread_id}")