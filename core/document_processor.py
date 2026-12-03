
from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_pdf_pages(file_path):
    """
    Extract text from a PDF, keeping its page information.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    reader = PdfReader(str(file_path))

    if reader.is_encrypted:
        raise ValueError("This PDF is password-protected.")

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()

        if not text:
            continue

        documents.append({
            "content": text,
            "metadata": {
                "source": file_path.name,
                "page": page_number,
                "file_path": str(file_path.resolve())
            }
        })

    if not documents:
        raise ValueError(
            "No readable text found in this PDF. "
            "It may contain scanned images instead of selectable text."
        )

    return documents


def split_pdf_into_chunks(file_path):
    """
    Split extracted PDF pages into smaller overlapping chunks.
    """

    pages = extract_pdf_pages(file_path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for page in pages:

        page_chunks = splitter.split_text(page["content"])

        for chunk_number, chunk_text in enumerate(page_chunks, start=1):

            if not chunk_text.strip():
                continue

            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **page["metadata"],
                    "chunk": chunk_number
                }
            })

    return chunks


def get_pdf_information(file_path):
    """
    Return basic information about a PDF.
    """

    pages = extract_pdf_pages(file_path)
    chunks = split_pdf_into_chunks(file_path)

    return {
        "filename": Path(file_path).name,
        "total_pages": len(pages),
        "total_chunks": len(chunks),
        "total_characters": sum(
            len(page["content"]) for page in pages
        )
    }
