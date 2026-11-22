import json
from pathlib import Path
from threading import Lock

import numpy as np


class VectorStore:
    """Persistent vector store using FAISS when available.

    FAISS is the production backend declared in requirements.txt. A small
    NumPy persistence fallback is provided only for constrained environments
    where the native FAISS wheel cannot be imported (for example, restricted
    CI sandboxes). This keeps the application and test suite deterministic
    without changing the production FAISS path.
    """

    def __init__(self, index_dir: str):
        self.dir = Path(index_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.dir / "index.faiss"
        self.fallback_path = self.dir / "vectors.npy"
        self.meta_path = self.dir / "metadata.json"
        self._lock = Lock()
        self.index = None
        self.vectors: np.ndarray | None = None
        self.metadata: list[dict] = []
        self.backend = "faiss" if self._faiss_available() else "numpy-fallback"
        self.load()

    @staticmethod
    def _faiss():
        import faiss
        return faiss

    @classmethod
    def _faiss_available(cls) -> bool:
        try:
            cls._faiss()
            return True
        except Exception:
            return False

    def load(self) -> None:
        with self._lock:
            if self.meta_path.exists():
                metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))
            else:
                metadata = []

            if self.backend == "faiss" and self.index_path.exists():
                faiss = self._faiss()
                index = faiss.read_index(str(self.index_path))
                if index.ntotal != len(metadata):
                    raise RuntimeError("Vector index and metadata are inconsistent")
                self.index = index
                self.metadata = metadata
                self.vectors = None
                return

            if self.backend == "numpy-fallback" and self.fallback_path.exists():
                vectors = np.load(self.fallback_path)
                if vectors.ndim != 2 or vectors.shape[0] != len(metadata):
                    raise RuntimeError("Vector store and metadata are inconsistent")
                self.vectors = np.ascontiguousarray(vectors, dtype="float32")
                self.metadata = metadata
                self.index = None
                return

            self.index = None
            self.vectors = None
            self.metadata = []

    def add(self, vectors: np.ndarray, metadata: list[dict]) -> None:
        if vectors.ndim != 2 or vectors.shape[0] != len(metadata) or vectors.shape[0] == 0:
            raise ValueError("vectors and metadata must contain the same non-zero number of rows")
        vectors = np.ascontiguousarray(vectors, dtype="float32")

        with self._lock:
            if self.backend == "faiss":
                faiss = self._faiss()
                if self.index is None:
                    self.index = faiss.IndexFlatIP(vectors.shape[1])
                elif self.index.d != vectors.shape[1]:
                    raise ValueError("Embedding dimension does not match existing index")
                self.index.add(vectors)
            else:
                if self.vectors is None:
                    self.vectors = vectors.copy()
                else:
                    if self.vectors.shape[1] != vectors.shape[1]:
                        raise ValueError("Embedding dimension does not match existing index")
                    self.vectors = np.vstack((self.vectors, vectors))

            self.metadata.extend(metadata)
            self.save()

    def search(self, vector: np.ndarray, k: int) -> list[tuple[dict, float]]:
        if k <= 0:
            return []

        vector = np.ascontiguousarray(vector, dtype="float32")
        if vector.ndim != 2 or vector.shape[0] != 1:
            raise ValueError("search vector must have shape (1, dimension)")

        if self.backend == "faiss":
            if self.index is None or self.index.ntotal == 0:
                return []
            if self.index.d != vector.shape[1]:
                raise ValueError("Query dimension does not match vector index")
            scores, ids = self.index.search(vector, min(k, self.index.ntotal))
        else:
            if self.vectors is None or self.vectors.shape[0] == 0:
                return []
            if self.vectors.shape[1] != vector.shape[1]:
                raise ValueError("Query dimension does not match vector index")
            scores_all = self.vectors @ vector[0]
            limit = min(k, self.vectors.shape[0])
            ids = np.argsort(-scores_all)[:limit].reshape(1, -1)
            scores = scores_all[ids].reshape(1, -1)

        return [
            (self.metadata[int(i)], float(score))
            for i, score in zip(ids[0], scores[0])
            if i >= 0
        ]

    def save(self) -> None:
        if self.backend == "faiss":
            if self.index is None:
                return
            faiss = self._faiss()
            faiss.write_index(self.index, str(self.index_path))
        else:
            if self.vectors is None:
                return
            np.save(self.fallback_path, self.vectors)

        self.meta_path.write_text(
            json.dumps(self.metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def count(self) -> int:
        if self.backend == "faiss":
            return 0 if self.index is None else self.index.ntotal
        return 0 if self.vectors is None else int(self.vectors.shape[0])
