from ai_engine.document_loader import load_pdf
from ai_engine.text_splitter import split_documents
from ai_engine.vector_store import (
    create_vector_store,
    save_vector_store
)


def index_document(document):

    # 1. Extract text from the uploaded PDF
    pages = load_pdf(document.file.path)

    # 2. Split extracted text into chunks
    chunks = split_documents(pages)

    if not chunks:
        raise ValueError("No text could be extracted from this PDF")

    # 3. Attach document information to every chunk
    for chunk in chunks:
        chunk.metadata["document_id"] = document.id
        chunk.metadata["document_title"] = document.title

    # 4. Generate embeddings and create FAISS index
    vector_store = create_vector_store(chunks)

    # 5. Save the index permanently
    save_vector_store(vector_store, document.id)

    return {
        "document_id": document.id,
        "pages": len(pages),
        "chunks": len(chunks)
    }
