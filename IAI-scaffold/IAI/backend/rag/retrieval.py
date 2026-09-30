"""
Vector store interface. Swap the in-memory placeholder for
pgvector, Pinecone, Weaviate, Qdrant, etc.
"""
from typing import Any, Dict, List

# Placeholder in-memory store: { company_id: [ {chunk, vector, source} ] }
_VECTOR_STORE: Dict[str, List[Dict[str, Any]]] = {}


def store_chunks(company_id: str, chunks: List[str], vectors: List[List[float]], source: str) -> None:
    entries = _VECTOR_STORE.setdefault(company_id, [])
    for chunk, vector in zip(chunks, vectors):
        entries.append({"chunk": chunk, "vector": vector, "source": source})


def search(company_id: str, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
    """
    TODO: replace with real cosine-similarity / ANN search.
    Must only ever search within the requesting company's tenant data.
    """
    entries = _VECTOR_STORE.get(company_id, [])
    return entries[:top_k]
