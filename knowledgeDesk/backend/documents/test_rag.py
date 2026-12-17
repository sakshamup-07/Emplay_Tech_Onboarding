
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

from django.test import TestCase

from documents.models import Document
from ai_engine.qa_service import answer_question


class RAGServiceTests(TestCase):

    def create_test_document(self):

        return Document.objects.create(
            title="Test document",
            file="documents/test.pdf"
        )

    def test_no_documents_returns_fallback(self):

        result = answer_question("What is Django?")

        self.assertEqual(
            result["answer"],
            "No documents have been uploaded yet."
        )

        self.assertEqual(result["sources"], [])

    @patch("ai_engine.qa_service.get_gemini_client")
    @patch("ai_engine.qa_service.search_all_documents")
    def test_irrelevant_question_does_not_call_gemini(
        self,
        mock_search,
        mock_gemini
    ):

        self.create_test_document()

        # Simulate FAISS finding no relevant chunks.
        mock_search.return_value = []

        result = answer_question("What is the capital of Japan?")

        self.assertIn(
            "couldn't find relevant information",
            result["answer"]
        )

        self.assertEqual(result["sources"], [])

        # Gemini should never be called.
        mock_gemini.assert_not_called()

    @patch("ai_engine.qa_service.get_gemini_client")
    @patch("ai_engine.qa_service.search_all_documents")
    def test_relevant_question_generates_answer(
        self,
        mock_search,
        mock_gemini
    ):

        self.create_test_document()

        # Simulate a relevant PDF chunk.
        fake_chunk = SimpleNamespace(
            page_content="Employees must work 40 hours per week.",
            metadata={
                "document_title": "Test document",
                "page": 2
            }
        )

        mock_search.return_value = [
            {
                "score": 0.65,
                "chunk": fake_chunk,
                "document_id": 1
            }
        ]

        # Simulate Gemini's response.
        fake_client = MagicMock()

        fake_client.models.generate_content.return_value.text = (
            "Employees must work 40 hours per week."
        )

        mock_gemini.return_value = fake_client

        result = answer_question(
            "How many hours must employees work?"
        )

        self.assertEqual(
            result["answer"],
            "Employees must work 40 hours per week."
        )

        self.assertEqual(
            result["sources"],
            [
                {
                    "document_title": "Test document",
                    "page": 3
                }
            ]
        )

        # Gemini should be called exactly once.
        fake_client.models.generate_content.assert_called_once()
