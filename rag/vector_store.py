"""
rag/vector_store.py
-------------------
ChromaDB client singleton.
Uses sentence-transformers/all-MiniLM-L6-v2 for local embeddings (no API cost).
Persists the vector store to chroma_db/ in the project root.
"""

import os
from typing import Optional
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

_CHROMA_PATH = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
_COLLECTION_NAME = "schemes"

_embedding_fn = SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

_client: Optional[chromadb.PersistentClient] = None
_collection = None


def get_collection():
    """Return the ChromaDB collection, creating it if needed."""
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=_CHROMA_PATH)
        _collection = _client.get_or_create_collection(
            name=_COLLECTION_NAME,
            embedding_function=_embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection
