import pytest

from app.chunker import chunk_text


def test_chunker_creates_overlap_chunks():
    text = "word " * 500
    chunks = chunk_text(text, 100, 20)
    assert len(chunks) > 1
    assert all(chunks)


def test_chunker_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("hello", 10, 10)
