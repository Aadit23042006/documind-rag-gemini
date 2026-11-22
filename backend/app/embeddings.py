from functools import lru_cache

import numpy as np


@lru_cache(maxsize=1)
def get_model(name: str):
    # Lazy import keeps lightweight API startup/test tooling independent of the
    # optional heavyweight transformer runtime. Production ingestion imports it.
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(name)


def embed(texts: list[str], model_name: str) -> np.ndarray:
    if not texts:
        return np.empty((0, 0), dtype="float32")
    model = get_model(model_name)
    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
        convert_to_numpy=True,
    )
    return np.asarray(vectors, dtype="float32")
