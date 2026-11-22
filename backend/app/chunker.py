import re


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> list[str]:
    """Create deterministic, overlapping character chunks on whitespace/sentence boundaries."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and smaller than chunk_size")

    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        if end < length:
            sentence = text.rfind(". ", start, end)
            whitespace = text.rfind(" ", start, end)
            boundary = max(sentence + 2 if sentence != -1 else -1, whitespace)
            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= length:
            break
        start = end - overlap

    return chunks
