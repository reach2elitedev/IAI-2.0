"""
RAE Knowledge Base (RAG Layer)
-------------------------------
A dependency-free retrieval engine over local text documents.

This uses TF-style term overlap scoring so it runs with zero external
libraries. Swap `search()` for a real embeddings + vector-store lookup
(e.g. pgvector, Pinecone, Chroma) when you're ready to scale retrieval
quality — the interface (query -> list[dict]) stays the same.
"""
import os
import re
import math
from collections import Counter

DOCS_DIR = os.path.join(os.path.dirname(__file__), "documents")

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "to", "of",
    "and", "or", "in", "on", "for", "with", "as", "by", "at", "from", "this",
    "that", "it", "our", "we", "you", "your", "i", "what", "how", "do",
    "does", "can", "will", "should", "please", "tell", "me", "about",
}


def _tokenize(text):
    words = re.findall(r"[a-zA-Z']+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def _load_documents():
    docs = []
    if not os.path.isdir(DOCS_DIR):
        return docs
    for fname in sorted(os.listdir(DOCS_DIR)):
        if fname.endswith(".txt"):
            path = os.path.join(DOCS_DIR, fname)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            docs.append({"filename": fname, "content": content})
    return docs


def search(query, top_k=3):
    """Return the top_k most relevant document chunks for a query."""
    docs = _load_documents()
    if not docs:
        return []

    query_terms = _tokenize(query)
    if not query_terms:
        return []

    scored = []
    for doc in docs:
        paragraphs = [p.strip() for p in doc["content"].split("\n\n") if p.strip()]
        for para in paragraphs:
            para_terms = _tokenize(para)
            if not para_terms:
                continue
            counts = Counter(para_terms)
            score = sum(counts.get(term, 0) for term in query_terms)
            # normalize slightly by paragraph length to avoid bias toward long paragraphs
            score = score / math.sqrt(len(para_terms))
            if score > 0:
                scored.append({
                    "filename": doc["filename"],
                    "snippet": para[:400],
                    "score": round(score, 3),
                })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


def list_documents():
    docs = _load_documents()
    return [{"filename": d["filename"], "chars": len(d["content"])} for d in docs]


def add_document(filename, content):
    os.makedirs(DOCS_DIR, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_.\-]", "_", filename)
    if not safe_name.endswith(".txt"):
        safe_name += ".txt"
    path = os.path.join(DOCS_DIR, safe_name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return safe_name
