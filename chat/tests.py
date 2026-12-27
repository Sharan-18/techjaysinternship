"""Automated tests for the chat application."""

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ChatThread


class AuthenticationTests(TestCase):
    """Test user authentication and access restrictions."""

    def setUp(self):
        """Create a test user."""
        self.user = get_user_model().objects.create_user(
            username="testuser",
            password="TestPass@12345",
        )

    def test_anonymous_user_redirected_to_login(self):
        """Verify anonymous users cannot access the home page."""
        response = self.client.get(reverse("chat:home"))

        self.assertRedirects(
            response,
            f'{reverse("chat:login")}?next={reverse("chat:home")}',
        )

    def test_authenticated_user_can_access_home(self):
        """Verify logged-in users can access the home page."""
        self.client.force_login(self.user)

        response = self.client.get(reverse("chat:home"))

        self.assertEqual(response.status_code, 200)

    def test_valid_login(self):
        """Verify valid credentials allow login."""
        response = self.client.post(
            reverse("chat:login"),
            {
                "username": "testuser",
                "password": "TestPass@12345",
            },
        )

        self.assertRedirects(response, reverse("chat:home"))

    def test_valid_signup(self):
        """Verify a new user can register successfully."""
        response = self.client.post(
            reverse("chat:signup"),
            {
                "username": "newuser",
                "password1": "SecurePass@98765",
                "password2": "SecurePass@98765",
            },
        )

        self.assertRedirects(response, reverse("chat:login"))
        self.assertTrue(
            get_user_model().objects.filter(
                username="newuser"
            ).exists()
        )

    def test_invalid_signup(self):
        """Verify mismatched passwords prevent registration."""
        response = self.client.post(
            reverse("chat:signup"),
            {
                "username": "invaliduser",
                "password1": "SecurePass@98765",
                "password2": "DifferentPass@123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(
                username="invaliduser"
            ).exists()
        )

    def test_logout(self):
        """Verify users can log out successfully."""
        self.client.force_login(self.user)

        response = self.client.post(reverse("chat:logout"))

        self.assertRedirects(response, reverse("chat:login"))
        self.assertNotIn("_auth_user_id", self.client.session)


class ChatOwnershipTests(TestCase):
    """Test chat ownership and access restrictions."""

    def setUp(self):
        """Create two users with separate conversations."""
        self.user = get_user_model().objects.create_user(
            username="owner",
            password="OwnerPass@12345",
        )
        self.other_user = get_user_model().objects.create_user(
            username="otheruser",
            password="OtherPass@12345",
        )

        self.thread = ChatThread.objects.create(
            user=self.user,
            title="My Conversation",
        )
        self.other_thread = ChatThread.objects.create(
            user=self.other_user,
            title="Private Conversation",
        )

        self.client.force_login(self.user)

    def test_user_can_access_own_chat(self):
        """Verify users can access their own conversations."""
        response = self.client.get(
            reverse("chat:detail", args=[self.thread.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_user_cannot_access_other_chat(self):
        """Verify another user's conversation is protected."""
        response = self.client.get(
            reverse("chat:detail", args=[self.other_thread.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_chat_history_is_private(self):
        """Verify only owned conversations appear in history."""
        response = self.client.get(reverse("chat:home"))

        self.assertContains(response, "My Conversation")
        self.assertNotContains(response, "Private Conversation")

    def test_unauthorized_message_submission(self):
        """Prevent users from modifying another user's chat."""
        response = self.client.post(
            reverse("chat:send_message", args=[self.other_thread.pk]),
            {"message": "Unauthorized message"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.other_thread.message_set.count(), 0)


class ChatFunctionalityTests(TestCase):
    """Test conversation creation and AI message handling."""

    def setUp(self):
        """Create a logged-in user and an empty conversation."""
        self.user = get_user_model().objects.create_user(
            username="chatuser",
            password="ChatPass@12345",
        )

        self.client.force_login(self.user)

        self.thread = ChatThread.objects.create(
            user=self.user,
            title="New Chat",
        )

        self.send_url = reverse(
            "chat:send_message",
            args=[self.thread.pk],
        )

    def test_create_new_chat(self):
        """Verify users can create new conversations."""
        response = self.client.post(reverse("chat:new_chat"))

        self.assertEqual(
            ChatThread.objects.filter(user=self.user).count(),
            2,
        )

        new_thread = ChatThread.objects.filter(
            user=self.user
        ).exclude(pk=self.thread.pk).get()

        self.assertEqual(new_thread.title, "New Chat")
        self.assertRedirects(
            response,
            reverse("chat:detail", args=[new_thread.pk]),
        )

    @patch("chat.views.generate_ai_response")
    def test_automatic_chat_title(self, mock_ai):
        """Verify the first message becomes the chat title."""
        mock_ai.return_value = "Python is a programming language."

        self.client.post(
            self.send_url,
            {"message": "What is Python?"},
        )

        self.thread.refresh_from_db()

        self.assertEqual(self.thread.title, "What is Python?")

    @patch("chat.views.generate_ai_response")
    def test_ai_response_storage(self, mock_ai):
        """Verify user messages and AI responses are stored."""
        mock_ai.return_value = "Hello! How can I help you?"

        response = self.client.post(
            self.send_url,
            {"message": "Hello"},
        )

        stored_messages = list(
            self.thread.message_set.order_by("created_at", "id")
        )

        self.assertEqual(len(stored_messages), 2)

        self.assertEqual(stored_messages[0].role, "user")
        self.assertEqual(stored_messages[0].content, "Hello")

        self.assertEqual(stored_messages[1].role, "assistant")
        self.assertEqual(
            stored_messages[1].content,
            "Hello! How can I help you?",
        )

        mock_ai.assert_called_once()

        self.assertRedirects(
            response,
            reverse("chat:detail", args=[self.thread.pk]),
        )

    @patch("chat.views.generate_ai_response")
    def test_conversation_continuation(self, mock_ai):
        """Verify previous messages are passed to the AI service."""
        self.thread.title = "Introduction"
        self.thread.save(update_fields=["title"])

        self.thread.message_set.create(
            role="user",
            content="My name is Sharan.",
        )

        self.thread.message_set.create(
            role="assistant",
            content="Nice to meet you, Sharan.",
        )

        captured_history = []

        def fake_response(messages):
            """Capture the conversation supplied to the AI."""
            captured_history.extend(
                (message.role, message.content)
                for message in messages
            )
            return "Your name is Sharan."

        mock_ai.side_effect = fake_response

        self.client.post(
            self.send_url,
            {"message": "What is my name?"},
        )

        self.assertEqual(
            captured_history,
            [
                ("user", "My name is Sharan."),
                ("assistant", "Nice to meet you, Sharan."),
                ("user", "What is my name?"),
            ],
        )

        self.assertEqual(self.thread.message_set.count(), 4)

        self.thread.refresh_from_db()
        self.assertEqual(self.thread.title, "Introduction")

    @patch("chat.views.generate_ai_response")
    def test_empty_message_rejected(self, mock_ai):
        """Verify empty messages are not stored or sent to AI."""
        response = self.client.post(
            self.send_url,
            {"message": "   "},
            follow=True,
        )

        self.assertEqual(self.thread.message_set.count(), 0)
        self.assertContains(response, "Please enter a message.")

        mock_ai.assert_not_called()

    @patch("chat.views.generate_ai_response")
    def test_api_failure_handling(self, mock_ai):
        """Verify AI failures are handled without losing user input."""
        mock_ai.return_value = None

        response = self.client.post(
            self.send_url,
            {"message": "Hello"},
            follow=True,
        )

        self.assertEqual(self.thread.message_set.count(), 1)

        stored_message = self.thread.message_set.get()

        self.assertEqual(stored_message.role, "user")
        self.assertEqual(stored_message.content, "Hello")

        self.assertContains(
            response,
            "AI is temporarily unavailable. Please try again.",
        )

class ChatDeletionTests(TestCase):
    """Test chat deletion and security restrictions."""

    def setUp(self):
        """Create users, conversations and associated messages."""

        self.user = get_user_model().objects.create_user(
            username="deleteuser",
            password="DeletePass@12345",
        )

        self.other_user = get_user_model().objects.create_user(
            username="otherdeleteuser",
            password="OtherPass@12345",
        )

        self.thread = ChatThread.objects.create(
            user=self.user,
            title="Delete Test Conversation",
        )

        self.other_thread = ChatThread.objects.create(
            user=self.other_user,
            title="Protected Conversation",
        )

        self.thread.message_set.create(
            role="user",
            content="Test question",
        )

        self.thread.message_set.create(
            role="assistant",
            content="Test response",
        )

        self.delete_url = reverse(
            "chat:delete_chat",
            args=[self.thread.pk],
        )

        self.client.force_login(self.user)

    def test_user_can_delete_own_chat(self):
        """Verify users can delete their own conversations."""

        response = self.client.post(self.delete_url)

        self.assertRedirects(response, reverse("chat:home"))

        self.assertFalse(
            ChatThread.objects.filter(pk=self.thread.pk).exists()
        )

        self.assertTrue(
            ChatThread.objects.filter(
                pk=self.other_thread.pk
            ).exists()
        )

    def test_associated_messages_deleted(self):
        """Verify deleting a thread removes its messages."""

        self.assertEqual(self.thread.message_set.count(), 2)

        self.client.post(self.delete_url)

        self.assertEqual(self.thread.message_set.count(), 0)

    def test_user_cannot_delete_other_chat(self):
        """Prevent deletion of another user's conversation."""

        response = self.client.post(
            reverse(
                "chat:delete_chat",
                args=[self.other_thread.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            ChatThread.objects.filter(
                pk=self.other_thread.pk
            ).exists()
        )

    def test_anonymous_user_cannot_delete_chat(self):
        """Prevent unauthenticated users from deleting chats."""

        self.client.logout()

        response = self.client.post(self.delete_url)

        self.assertRedirects(
            response,
            f'{reverse("chat:login")}?next={self.delete_url}',
        )

        self.assertTrue(
            ChatThread.objects.filter(pk=self.thread.pk).exists()
        )

    def test_get_request_cannot_delete_chat(self):
        """Verify deletion requires a POST request."""

        response = self.client.get(self.delete_url)

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            ChatThread.objects.filter(pk=self.thread.pk).exists()
        )

    def test_delete_requires_csrf_token(self):
        """Reject deletion requests without a valid CSRF token."""

        self.client.handler.enforce_csrf_checks = True

        response = self.client.post(self.delete_url)

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            ChatThread.objects.filter(pk=self.thread.pk).exists()
        )
