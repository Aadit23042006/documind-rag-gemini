import numpy as np
import pytest

from app.vector_store import VectorStore


def test_vector_store_persists(tmp_path):
    store = VectorStore(str(tmp_path))
    vectors = np.array([[1.0, 0.0], [0.0, 1.0]], dtype="float32")
    store.add(vectors, [{"id": "a"}, {"id": "b"}])

    reopened = VectorStore(str(tmp_path))
    results = reopened.search(np.array([[1.0, 0.0]], dtype="float32"), 1)
    assert results[0][0]["id"] == "a"
    assert reopened.count() == 2
    assert reopened.backend in {"faiss", "numpy-fallback"}
