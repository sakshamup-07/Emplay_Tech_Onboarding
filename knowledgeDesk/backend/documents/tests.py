
import tempfile
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from .models import Document


class DocumentAPITests(TestCase):

    def setUp(self):
        self.temp_media = tempfile.TemporaryDirectory()

        self.settings_override = override_settings(
            MEDIA_ROOT=self.temp_media.name
        )
        self.settings_override.enable()

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword"
        )

        self.client.force_login(self.user)

    def tearDown(self):
        self.settings_override.disable()
        self.temp_media.cleanup()

    @patch("documents.views.index_document")
    def test_upload_document(self, mock_index):

        mock_index.return_value = {
            "pages": 3,
            "chunks": 10
        }

        uploaded_file = SimpleUploadedFile(
            "django.pdf",
            b"Sample PDF content",
            content_type="application/pdf"
        )

        response = self.client.post(
            "/api/documents/",
            {
                "title": "Django Basics",
                "description": "Django documentation",
                "file": uploaded_file
            }
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Document.objects.count(), 1)

        document = Document.objects.first()

        self.assertEqual(document.title, "Django Basics")
        self.assertTrue(response.json()["indexed"])

        mock_index.assert_called_once()

    def test_list_documents(self):

        Document.objects.create(
            title="Test Document",
            uploaded_by=self.user
        )

        response = self.client.get("/api/documents/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)

    def test_upload_without_title(self):

        uploaded_file = SimpleUploadedFile(
            "django.pdf",
            b"Sample PDF content",
            content_type="application/pdf"
        )

        response = self.client.post(
            "/api/documents/",
            {"file": uploaded_file}
        )

        self.assertEqual(response.status_code, 400)

    def test_unauthenticated_access(self):

        self.client.logout()

        response = self.client.get("/api/documents/")

        self.assertEqual(response.status_code, 401)
