from pathlib import Path
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .chunker import chunk_text
from .config import settings
from .embeddings import embed
from .llm import generate_answer
from .loaders import SUPPORTED, extract_text
from .schemas import AskRequest, AskResponse, IngestResponse, Source
from .vector_store import VectorStore

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Document-grounded Q&A using RAG, embeddings and FAISS.",
)

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

store = VectorStore(settings.index_dir)


def ingest(path: Path, filename: str) -> tuple[str, int]:
    text = extract_text(path)
    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise HTTPException(status_code=400, detail="The document contains no extractable text.")

    document_id = str(uuid.uuid4())
    vectors = embed(chunks, settings.embedding_model)
    metadata = [
        {"document_id": document_id, "filename": filename, "chunk_id": i, "text": chunk}
        for i, chunk in enumerate(chunks)
    ]
    store.add(vectors, metadata)
    return document_id, len(chunks)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "documind-rag",
        "version": settings.app_version,
        "indexed_chunks": store.count(),
        "llm_configured": bool(settings.gemini_api_key),
        "embedding_model": settings.embedding_model,
    }


@app.post("/api/documents", response_model=IngestResponse)
async def upload_document(file: UploadFile = File(...)):
    original_name = Path(file.filename or "document").name
    ext = Path(original_name).suffix.lower()
    if ext not in SUPPORTED:
        raise HTTPException(
            status_code=400,
            detail=f"Supported formats: {', '.join(sorted(SUPPORTED))}",
        )

    temp_dir = Path(settings.data_dir) / "uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp = temp_dir / f"{uuid.uuid4()}{ext}"

    try:
        content = await file.read(settings.max_upload_bytes + 1)
        if len(content) > settings.max_upload_bytes:
            raise HTTPException(status_code=413, detail="File exceeds the 10 MB upload limit.")
        temp.write_bytes(content)
        document_id, count = ingest(temp, original_name)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Document processing failed: {exc}") from exc
    finally:
        temp.unlink(missing_ok=True)

    return IngestResponse(
        document_id=document_id,
        filename=original_name,
        chunks_created=count,
        message="Document embedded and indexed successfully.",
    )


@app.post("/api/ask", response_model=AskResponse)
def ask(req: AskRequest):
    try:
        query_vector = embed([req.question], settings.embedding_model)
        results = [
            (metadata, score)
            for metadata, score in store.search(query_vector, req.top_k)
            if score >= settings.similarity_threshold
        ]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {exc}") from exc

    if not results:
        return AskResponse(
            answer="I cannot find sufficiently relevant information in the uploaded documents.",
            sources=[],
            retrieved_chunks=0,
            grounded=False,
        )

    context_parts: list[str] = []
    sources: list[Source] = []
    total_chars = 0
    for metadata, score in results:
        block = f"[{metadata['filename']} — chunk {metadata['chunk_id']}]\n{metadata['text']}"
        if total_chars + len(block) > settings.max_context_chars:
            break
        context_parts.append(block)
        total_chars += len(block)
        sources.append(
            Source(
                document_id=metadata["document_id"],
                filename=metadata["filename"],
                chunk_id=metadata["chunk_id"],
                score=round(score, 4),
                text=metadata["text"],
            )
        )

    try:
        answer, grounded = generate_answer(req.question, "\n\n---\n\n".join(context_parts))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM generation failed: {exc}") from exc

    return AskResponse(
        answer=answer,
        sources=sources,
        retrieved_chunks=len(sources),
        grounded=grounded,
    )
