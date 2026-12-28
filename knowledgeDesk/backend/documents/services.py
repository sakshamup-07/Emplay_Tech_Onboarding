from ai_engine.document_loader import load_pdf
from ai_engine.text_splitter import split_documents
from ai_engine.vector_store import (
    create_vector_store,
    save_vector_store
)


def index_document(document):

    pages = load_pdf(document.file.path)

    chunks = split_documents(pages)

    if not chunks:
        raise ValueError("No text could be extracted from this PDF")

    for chunk in chunks:
        chunk.metadata["document_id"] = document.id
        chunk.metadata["document_title"] = document.title

    vector_store = create_vector_store(chunks)

    save_vector_store(vector_store, document.id)

    return {
        "document_id": document.id,
        "pages": len(pages),
        "chunks": len(chunks)
    }
