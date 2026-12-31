
import time

from documents.models import Document

from ai_engine.llm import get_gemini_client
from ai_engine.query_expansion import expand_query
from ai_engine.vector_store import search_all_documents, MAX_DISTANCE


def answer_question(question):

    total_start = time.perf_counter()

    document_ids = list(
        Document.objects.values_list("id", flat=True)
    )

    if not document_ids:
        return {
            "answer": "No documents have been uploaded yet.",
            "sources": []
        }

    # Step 1: Expand the user's question.
    start = time.perf_counter()

    search_queries = expand_query(question)

    print(
        f"Query expansion: {time.perf_counter() - start:.2f}s"
    )

    # Step 2: Search FAISS using the original and expanded queries.
    start = time.perf_counter()

    results = search_all_documents(
        document_ids,
        search_queries,
        k=3,
        max_distance=MAX_DISTANCE,
        max_chunks_per_document=2
    )

    print(f"Retrieval: {time.perf_counter() - start:.2f}s")

    if not results:
        return {
            "answer": "I couldn't find relevant information in the uploaded documents.",
            "sources": []
        }

    # Step 3: Prepare context and sources.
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

    # Step 4: Generate the final answer using Gemini.
    prompt = f"""
You are KnowledgeDesk, an internal company help desk.

Answer the user's question using ONLY the provided document context.

STRICT RULES:

1. First, check whether the context contains information relevant to the question.

2. If the context contains information that answers the question:
   - Give a clear and direct answer using that information.
   - Include all relevant details.
   - DO NOT say that the information could not be found.
   - DO NOT append any fallback message.

3. If the context answers only part of the question:
   - Explain the information that is available.
   - Clearly mention which specific details are not available.

4. If the context contains no information relevant to the question, respond exactly:
"I couldn't find this information in the uploaded documents."

5. Never invent facts or use outside knowledge.

6. Do not contradict information already provided in your answer.

Document context:
{context}

User question:
{question}

Answer:
"""

    start = time.perf_counter()

    client = get_gemini_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    print(f"Gemini response: {time.perf_counter() - start:.2f}s")

    answer = response.text or "Gemini returned an empty response."

    fallback = "I couldn't find this information in the uploaded documents."

    if fallback in answer and answer.strip() != fallback:
        answer = answer.replace(fallback, "").strip()

    print(f"Total time: {time.perf_counter() - total_start:.2f}s")

    return {
        "answer": answer,
        "sources": sources
    }
