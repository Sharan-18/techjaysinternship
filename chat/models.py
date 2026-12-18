import datetime
from django.db import models
from django.conf import settings
from django.utils import timezone


class ChatThread(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def was_created_recently(self):
        return self.created_at >= (
            timezone.now() - datetime.timedelta(days=1)
        )


class Message(models.Model):
    thread = models.ForeignKey(
        ChatThread,
        on_delete=models.CASCADE
    )
    role = models.CharField(max_length=20)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content