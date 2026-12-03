
from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document

from config import (
    OLLAMA_HOST,
    EMBEDDING_MODEL,
    VECTOR_DB_DIR,
    RETRIEVAL_K
)

from core.document_processor import split_pdf_into_chunks


# =========================================================
# 1. EMBEDDING MODEL
# =========================================================

def get_embedding_model():
    """
    Connect to the locally installed Ollama embedding model.
    """

    return OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_HOST
    )


# =========================================================
# 2. CHROMADB CONNECTION
# =========================================================

def get_vector_store():
    """
    Open or create the persistent local ChromaDB collection.
    """

    Path(VECTOR_DB_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    embeddings = get_embedding_model()

    vector_store = Chroma(
        collection_name="lifedesk_documents",
        embedding_function=embeddings,
        persist_directory=str(VECTOR_DB_DIR)
    )

    return vector_store


# =========================================================
# 3. ADD PDF DOCUMENT TO VECTOR DATABASE
# =========================================================

def add_pdf_to_vector_store(file_path):
    """
    Extract, chunk, embed and store a PDF in ChromaDB.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    chunks = split_pdf_into_chunks(file_path)

    if not chunks:
        raise ValueError("No readable text chunks found.")

    vector_store = get_vector_store()

    # Remove older indexed copies of this filename.
    # This prevents duplicate chunks when re-uploading.
    vector_store.delete(
        where={"source": file_path.name}
    )

    documents = []

    for chunk in chunks:

        documents.append(
            Document(
                page_content=chunk["content"],
                metadata=chunk["metadata"]
            )
        )

    # Store chunks and their embeddings.
    vector_store.add_documents(documents)

    return {
        "filename": file_path.name,
        "chunks_indexed": len(documents),
        "status": "success"
    }


# =========================================================
# 4. SEARCH DOCUMENTS
# =========================================================

def search_documents(query, k=None):
    """
    Retrieve the most relevant document chunks.
    """

    query = query.strip()

    if not query:
        raise ValueError("Please enter a search question.")

    vector_store = get_vector_store()

    number_of_results = k if k is not None else RETRIEVAL_K

    results = vector_store.similarity_search_with_score(
        query,
        k=number_of_results
    )

    retrieved_documents = []

    for document, distance in results:

        retrieved_documents.append({
            "content": document.page_content,
            "source": document.metadata.get("source", "Unknown"),
            "page": document.metadata.get("page", "Unknown"),
            "chunk": document.metadata.get("chunk", "Unknown"),
            "distance": float(distance)
        })

    return retrieved_documents


# =========================================================
# 5. LIST INDEXED DOCUMENTS
# =========================================================

def get_indexed_documents():
    """
    Return the unique filenames stored in ChromaDB.
    """

    vector_store = get_vector_store()

    stored_data = vector_store.get(
        include=["metadatas"]
    )

    filenames = set()

    for metadata in stored_data.get("metadatas", []):
        if metadata and metadata.get("source"):
            filenames.add(metadata["source"])

    return sorted(filenames)


# =========================================================
# 6. DELETE AN INDEXED DOCUMENT
# =========================================================

def delete_indexed_document(filename):
    """
    Delete all indexed chunks belonging to a filename.
    """

    vector_store = get_vector_store()

    vector_store.delete(
        where={"source": filename}
    )

    return True
