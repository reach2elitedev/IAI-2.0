"""
Embedding generation. Swap the stub for OpenAI / Anthropic / local
sentence-transformers embeddings depending on your infra.
"""
from typing import List


def embed_text(text: str) -> List[float]:
    # TODO: call a real embedding model/API
    # Example (pseudo-code):
    #   response = embedding_client.embed(text)
    #   return response.vector
    return [0.0] * 768  # placeholder fixed-size zero vector
