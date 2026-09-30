"""
Document ingestion pipeline: company PDFs/SOPs/manuals/contracts ->
parsed text ready for chunking + embedding.
"""
from pathlib import Path
from typing import List


def parse_document(file_path: str) -> str:
    """
    TODO: dispatch by file type (pdf, docx, xlsx, txt) to the right parser.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(file_path)

    # Placeholder: real implementation should use pdfplumber / python-docx / etc.
    return path.read_text(errors="ignore")


def ingest_documents(file_paths: List[str], company_id: str) -> int:
    """Parse, chunk, and store embeddings for a batch of documents. Returns count ingested."""
    from rag.embeddings import embed_text
    from rag.retrieval import store_chunks

    count = 0
    for file_path in file_paths:
        text = parse_document(file_path)
        chunks = _chunk_text(text)
        vectors = [embed_text(chunk) for chunk in chunks]
        store_chunks(company_id=company_id, chunks=chunks, vectors=vectors, source=file_path)
        count += len(chunks)
    return count


def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks
