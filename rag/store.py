"""ChromaDB access (embedded for local dev, HTTP server mode in Podman)."""

from __future__ import annotations

import threading
from typing import Any

import chromadb

from backend.config import get_settings

_lock = threading.Lock()
_collection: Any = None


def get_collection() -> Any:
    """Return the shared collection, creating the client once (persistent connection)."""
    global _collection
    if _collection is None:
        with _lock:
            if _collection is None:
                settings = get_settings()
                if settings.chroma_mode == "http":
                    client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
                else:
                    client = chromadb.PersistentClient(path=str(settings.chroma_path))
                _collection = client.get_or_create_collection(
                    name=settings.chroma_collection,
                    metadata={"hnsw:space": "cosine", "description": "Repository code and history"},
                )
    return _collection


def set_collection(collection: Any) -> None:
    """Swap the collection (tests)."""
    global _collection
    _collection = collection


def sanitize_metadata(meta: dict[str, Any]) -> dict[str, str | int | float | bool]:
    """Chroma only stores scalars; drop None values."""
    clean: dict[str, str | int | float | bool] = {}
    for key, value in meta.items():
        if value is None:
            continue
        if isinstance(value, (str, int, float, bool)):
            clean[key] = value
        else:
            clean[key] = str(value)
    return clean
