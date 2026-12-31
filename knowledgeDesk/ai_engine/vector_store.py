
from pathlib import Path

from langchain_community.vectorstores import FAISS

from ai_engine.embeddings import get_embedding_model


VECTOR_DB_DIR = Path(__file__).resolve().parent / "vector_db"

_vector_store_cache = {}

MAX_DISTANCE = 1.5


def create_vector_store(chunks):

    if not chunks:
        raise ValueError("No document chunks provided")

    embedding_model = get_embedding_model()

    return FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model
    )


def save_vector_store(vector_store, document_id):

    save_path = VECTOR_DB_DIR / f"document_{document_id}"
    save_path.mkdir(parents=True, exist_ok=True)

    vector_store.save_local(str(save_path))

    _vector_store_cache[document_id] = vector_store


def load_vector_store(document_id):

    if document_id in _vector_store_cache:
        return _vector_store_cache[document_id]

    save_path = VECTOR_DB_DIR / f"document_{document_id}"

    if not save_path.exists():
        raise FileNotFoundError(
            f"No vector store found for document {document_id}"
        )

    embedding_model = get_embedding_model()

    vector_store = FAISS.load_local(
        str(save_path),
        embedding_model,
        allow_dangerous_deserialization=True
    )

    _vector_store_cache[document_id] = vector_store

    return vector_store


def search_documents(vector_store, query, k=3):

    return vector_store.similarity_search_with_score(
        query,
        k=k
    )


def search_all_documents(
    document_ids,
    query,
    k=3,
    max_distance=MAX_DISTANCE,
    max_chunks_per_document=2,
    relative_distance=0.15
):

    all_results = []

    # Support both a single query and multiple queries.
    if isinstance(query, str):
        queries = [query]
    else:
        queries = list(query)

    # Remove empty and duplicate queries.
    unique_queries = []
    seen_queries = set()

    for search_query in queries:

        search_query = search_query.strip()

        if not search_query:
            continue

        if search_query.lower() not in seen_queries:

            unique_queries.append(search_query)
            seen_queries.add(search_query.lower())

    # Search every document using every query.
    for document_id in document_ids:

        try:
            vector_store = load_vector_store(document_id)

        except FileNotFoundError:
            continue

        for search_query in unique_queries:

            results = search_documents(
                vector_store,
                search_query,
                k=k
            )

            for chunk, score in results:

                score = float(score)

                if score <= max_distance:

                    all_results.append({
                        "score": score,
                        "chunk": chunk,
                        "document_id": document_id
                    })

    # Sort results by similarity distance.
    all_results.sort(key=lambda item: item["score"])

    # Remove duplicate chunks.
    # Keep the lowest score when the same chunk appears in multiple searches.
    unique_results = {}

    for result in all_results:

        chunk = result["chunk"]
        document_id = result["document_id"]

        chunk_key = (
            document_id,
            chunk.metadata.get("page"),
            chunk.page_content
        )

        if chunk_key not in unique_results:

            unique_results[chunk_key] = result

        elif result["score"] < unique_results[chunk_key]["score"]:

            unique_results[chunk_key] = result

    all_results = list(unique_results.values())

    all_results.sort(key=lambda item: item["score"])

    if not all_results:
        return []

    # Keep results close to the best similarity score.
    best_score = all_results[0]["score"]

    filtered_results = [
        item for item in all_results
        if item["score"] <= best_score + relative_distance
    ]

    # Limit the number of chunks from each document.
    selected_results = []
    document_chunk_counts = {}

    for result in filtered_results:

        document_id = result["document_id"]

        current_count = document_chunk_counts.get(document_id, 0)

        if current_count >= max_chunks_per_document:
            continue

        selected_results.append(result)

        document_chunk_counts[document_id] = current_count + 1

    return selected_results
