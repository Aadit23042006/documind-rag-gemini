from typing import List

from pydantic import BaseModel, Field


class Source(BaseModel):
    document_id: str
    filename: str
    chunk_id: int
    score: float
    text: str


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    chunks_created: int
    message: str


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)


class AskResponse(BaseModel):
    answer: str
    sources: List[Source]
    retrieved_chunks: int
    grounded: bool
