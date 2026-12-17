
import time

from documents.models import Document

from ai_engine.llm import get_gemini_client
from ai_engine.vector_store import search_all_documents, MAX_DISTANCE


def answer_question(question):

    total_start = time.perf_counter()

    # 1. Get uploaded documents.
    document_ids = list(
        Document.objects.values_list("id", flat=True)
    )

    if not document_ids:
        return {
            "answer": "No documents have been uploaded yet.",
            "sources": []
        }

    # 2. Retrieve relevant chunks.
    start = time.perf_counter()

    results = search_all_documents(
        document_ids,
        question,
        k=3,
        max_distance=MAX_DISTANCE,
        max_chunks_per_document=2
    )

    print(f"Retrieval: {time.perf_counter() - start:.2f}s")

    # 3. Reject irrelevant questions.
    if not results:
        return {
            "answer": "I couldn't find relevant information in the uploaded documents.",
            "sources": []
        }

    # 4. Prepare context and sources.
    context_parts = []
    sources = []

    for result in results:

        chunk = result["chunk"]

        context_parts.append(
            f"Source document: {chunk.metadata.get('document_title')}\n"
            f"Content: {chunk.page_content}"
        )

        page_number = chunk.metadata.get("page")

        if isinstance(page_number, int):
            page_number += 1

        source = {
            "document_title": chunk.metadata.get("document_title"),
            "page": page_number
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    # 5. Prepare prompt.
    prompt = f"""
You are KnowledgeDesk, an internal company help desk.

Answer using ONLY the provided document context.

Use information only when it directly supports the answer.

If the context does not contain the answer, say:
"I couldn't find this information in the uploaded documents."

Do not invent facts.

Document context:
{context}

User question:
{question}
"""

    # 6. Generate answer using Gemini.
    start = time.perf_counter()

    client = get_gemini_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    print(f"Gemini response: {time.perf_counter() - start:.2f}s")

    answer = response.text or "Gemini returned an empty response."

    print(f"Total time: {time.perf_counter() - total_start:.2f}s")

    return {
        "answer": answer,
        "sources": sources
    }
