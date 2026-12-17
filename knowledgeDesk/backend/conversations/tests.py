import json

from django.test import TestCase
from django.contrib.auth.models import User

from .models import Conversation, Message


class ConversationAPITests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword"
        )
        self.client.force_login(self.user)

    def test_create_conversation(self):
        response = self.client.post(
            "/api/conversations/",
            data=json.dumps({"title": "Django Learning"}),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Conversation.objects.count(), 1)
        self.assertEqual(
            Conversation.objects.first().title,
            "Django Learning"
        )

    def test_list_conversations(self):
        Conversation.objects.create(
            user=self.user,
            title="Test Conversation"
        )

        response = self.client.get("/api/conversations/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)

    def test_unauthenticated_access(self):
        self.client.logout()

        response = self.client.get("/api/conversations/")

        self.assertEqual(response.status_code, 401)


class MessageAPITests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword"
        )
        self.client.force_login(self.user)

        self.conversation = Conversation.objects.create(
            user=self.user,
            title="Test Conversation"
        )

        self.url = (
            f"/api/conversations/{self.conversation.id}/messages/"
        )

    def test_create_message(self):
        response = self.client.post(
            self.url,
            data=json.dumps({
                "content": "How do I use Django?"
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Message.objects.count(), 1)
        self.assertEqual(
            Message.objects.first().content,
            "How do I use Django?"
        )

    def test_list_messages(self):
        Message.objects.create(
            conversation=self.conversation,
            role=Message.Role.USER,
            content="Hello"
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["messages"]), 1)

    def test_empty_message_rejected(self):
        response = self.client.post(
            self.url,
            data=json.dumps({"content": "   "}),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_other_users_conversation_not_accessible(self):
        self.client.logout()

        other_user = User.objects.create_user(
            username="anotheruser",
            password="testpassword"
        )
        self.client.force_login(other_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)
