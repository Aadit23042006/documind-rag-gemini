# DocuMind RAG — Task 4

## RAG, Embeddings & Vector Databases

DocuMind is a document-grounded Question & Answer application implementing the required company RAG pipeline:

> **Document → Chunking → Embeddings → Vector Database → Retrieval → LLM → Grounded Answer**

The project uses **Google Gemini** for answer generation, **Sentence Transformers** for semantic embeddings, and **FAISS** for vector similarity search.

---

## Company Objectives Covered

### 1. Understand Hallucinations + RAG

DocuMind uses Retrieval-Augmented Generation (RAG) to ground answers in information retrieved from uploaded documents.

The application:

- Retrieves relevant document chunks before generation.
- Sends only retrieved context to the Gemini model.
- Uses a strict grounding instruction for answer generation.
- Rejects unsupported questions when sufficiently relevant evidence cannot be found.
- Returns source evidence so users can verify the generated answer.

This reduces the risk of unsupported LLM responses.

### 2. Embeddings, Semantic Similarity, Document Processing, Chunking & Vector Database

The application implements the complete document-processing pipeline:

- PDF document extraction
- DOCX document extraction
- TXT document extraction
- Markdown document extraction
- Configurable text chunking
- Configurable chunk overlap
- Sentence Transformer embeddings
- Normalized embedding vectors
- FAISS similarity search
- Persistent FAISS index and metadata

Default embedding model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

### 3. Connect Retrieved Context to an LLM

After a user submits a question:

1. The question is converted into an embedding.
2. FAISS performs semantic similarity search.
3. Top-K document chunks are retrieved.
4. A similarity threshold filters weak matches.
5. Retrieved context is bounded by a context-size limit.
6. The retrieved context is supplied to Gemini.
7. Gemini generates a grounded answer.

The primary verified Gemini model is:

```text
gemini-2.5-flash
```

### 4. Build "Chat With Your Documents"

The React/Vite frontend provides the complete user flow:

```text
Upload Document
      ↓
Document Processing
      ↓
Chunking
      ↓
Embeddings
      ↓
FAISS Indexing
      ↓
Ask Question
      ↓
Semantic Retrieval
      ↓
Gemini Generation
      ↓
Answer + Retrieved Evidence
```

---

# Architecture

```text
                    React / Vite UI
                          │
                          │ REST API
                          ▼
                    FastAPI Backend
                          │
          ┌───────────────┼────────────────┐
          │               │                │
          ▼               ▼                ▼
   Document Loader      Chunker       Embeddings
   PDF/DOCX/TXT/MD     Size +         Sentence
                       Overlap         Transformers
          │               │                │
          └───────────────┼────────────────┘
                          ▼
                    FAISS Vector DB
                          │
                          ▼
                 Semantic Retrieval
                 Top-K + Threshold
                          │
                          ▼
                  Retrieved Context
                          │
                          ▼
                  Gemini 2.5 Flash
                          │
                          ▼
              Grounded Answer + Sources
```

---

# Technology Stack

## Backend

- Python
- FastAPI
- Pydantic Settings
- Sentence Transformers
- FAISS
- PyPDF
- python-docx
- HTTPX
- Pytest

## Frontend

- React
- Vite
- JavaScript
- REST API integration

## LLM

- Google Gemini Developer API
- Primary model: `gemini-2.5-flash`

## Vector Database

- FAISS
- JSON metadata persistence

## Embedding Model

```text
sentence-transformers/all-MiniLM-L6-v2
```

---

# Quick Start

## Prerequisites

Install:

- Python 3.x
- Node.js
- npm
- Docker Desktop (optional, for Docker-based execution)

---

# 1. Configure Gemini

Create a local environment file from the provided example.

For the backend:

```powershell
Copy-Item ".\backend\.env.example" ".\backend\.env"
```

Set your own Gemini API key in `backend/.env`:

```env
GEMINI_API_KEY=YOUR_REAL_GEMINI_API_KEY
GEMINI_MODEL=gemini-2.5-flash
GEMINI_FALLBACK_MODEL=gemini-2.5-flash
```

Do **not** commit `.env` files or API keys to GitHub.

The repository contains `.env.example` files for configuration reference.

---

# 2. Start the Backend

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

Health endpoint:

```text
http://localhost:8000/health
```

---

# 3. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

The frontend uses the configured API URL to communicate with the FastAPI backend.

---

# Docker Quick Start

Docker Desktop is required.

From the repository root:

```bash
docker compose up --build
```

After the containers start:

Frontend:

```text
http://localhost:5173
```

Backend:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

Health:

```text
http://localhost:8000/health
```

---

# Demo Document

A sample document is included in the repository:

```text
sample_document.txt
```

Upload this document through the frontend or API.

Example question:

```text
What vector database does DocuMind use?
```

Expected grounded answer:

```text
DocuMind uses FAISS as its vector database.
```

Another example:

```text
What embedding model does the system use?
```

Expected answer:

```text
The system uses the sentence-transformers/all-MiniLM-L6-v2 embedding model.
```

---

# Without a Gemini API Key

Document processing, chunking, embedding generation, and vector retrieval are implemented independently of Gemini.

If the Gemini API key is not configured, the application reports that LLM generation is not configured rather than fabricating an answer.

A real Gemini API key is required for end-to-end document-grounded answer generation.

---

# RAG Pipeline

The complete implementation follows:

```text
Document
   ↓
Text Extraction
   ↓
Text Chunking
   ↓
Sentence Transformer Embeddings
   ↓
FAISS Vector Index
   ↓
Question Embedding
   ↓
Semantic Similarity Search
   ↓
Similarity Threshold
   ↓
Top-K Retrieved Context
   ↓
Gemini
   ↓
Grounded Answer
   ↓
Source Evidence
```

---

# Document Processing

Supported document formats include:

```text
PDF
DOCX
TXT
MD
```

Documents are processed before indexing.

The pipeline extracts text and divides it into overlapping chunks using configurable chunking parameters.

Current verified default embedding model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

---

# Chunking

Chunking is used to divide large documents into smaller retrieval units.

The backend supports configurable:

- Chunk size
- Chunk overlap

Overlapping chunks help preserve contextual continuity between neighboring chunks.

---

# Embeddings

Each document chunk is converted into a semantic vector using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The user's question is embedded using the same embedding model.

This allows the system to compare the semantic meaning of the question against stored document chunks.

---

# Vector Database

DocuMind uses:

```text
FAISS
```

as its vector database/search engine.

The application uses normalized embeddings with FAISS inner-product similarity search, providing cosine-equivalent similarity behavior for normalized vectors.

Document metadata is stored alongside the vector index so retrieved results can be associated with:

- Document ID
- Filename
- Chunk ID
- Chunk text
- Similarity score

---

# Retrieval

The retrieval process uses:

- Question embeddings
- FAISS semantic similarity search
- Top-K retrieval
- Configurable similarity threshold
- Context-size budget

Weak retrieval matches can be rejected when they fall below the configured similarity threshold.

Only sufficiently relevant evidence is passed into the grounded generation stage.

---

# Hallucination Controls

DocuMind implements several controls designed to reduce unsupported answers:

### 1. Retrieval Grounding

The LLM receives retrieved document context instead of relying only on general model knowledge.

### 2. Similarity Threshold

Weak semantic matches can be rejected.

### 3. Context Budget

Retrieved context is bounded before being passed to the LLM.

### 4. Grounded Generation Instruction

The Gemini prompt instructs the model to answer using the supplied document context.

### 5. Insufficient Evidence Response

When sufficiently relevant information cannot be found, the application can return an explicit insufficient-evidence response rather than inventing an answer.

### 6. Source Evidence

The frontend displays retrieved evidence including:

- Filename
- Chunk ID
- Similarity score
- Retrieved text

This makes the answer traceable back to the uploaded document.

---

# API

## Health

```http
GET /health
```

Returns service status, indexed chunk count, LLM configuration status, and embedding model information.

Example:

```json
{
  "status": "ok",
  "service": "documind-rag",
  "version": "1.0.0",
  "indexed_chunks": 2,
  "llm_configured": true,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
}
```

---

## Upload Document

```http
POST /api/documents
```

Uploads and indexes a supported document.

Supported formats:

```text
PDF
DOCX
TXT
MD
```

The response includes the document ID, filename, number of created chunks, and indexing status.

---

## Ask Question

```http
POST /api/ask
```

Performs:

```text
Question
→ Embedding
→ FAISS Retrieval
→ Context Filtering
→ Gemini Generation
→ Grounded Answer
```

The response includes the generated answer and retrieved source evidence.

---

# Security / Production Hygiene

- Gemini API keys are loaded from environment variables.
- Real `.env` files are excluded from Git.
- `.env.example` files provide configuration templates.
- Upload size is limited by the backend configuration.
- Uploaded temporary processing files are handled by the backend.
- CORS is configurable.
- Docker configuration is included.
- Runtime indexes and uploaded data are excluded from source control.
- Virtual environments are excluded from source control.
- Node dependencies are excluded from source control.
- Python cache files are excluded from source control.

**Never commit a real Gemini API key to GitHub.**

---

# Testing

The backend includes automated tests covering core RAG functionality.

Run from the repository root:

```powershell
cd backend
pytest -v
```

Verified test result:

```text
6 passed
```

The verified test suite includes coverage for:

- API health
- Text chunking
- RAG flow
- Vector-store behavior
- Persistence
- API/RAG integration boundaries

---

# Verified End-to-End RAG Testing

The application has been tested with a real uploaded document and real Gemini generation.

Verified pipeline:

```text
Document upload
        ↓
2 document chunks created
        ↓
Sentence Transformer embeddings
        ↓
FAISS indexing
        ↓
Semantic retrieval
        ↓
Gemini generation
        ↓
Grounded answer
        ↓
Retrieved evidence displayed
```

A verified example question:

```text
What vector database does DocuMind use?
```

Result:

```text
DocuMind uses FAISS as its vector database.
```

Retrieved evidence contained the source statement identifying FAISS as the vector database.

---

# Hallucination / Unsupported Question Test

The application was also tested with an unrelated question that was not supported by the uploaded document.

The system returned an insufficient-information response rather than fabricating a document-grounded answer.

This verifies the retrieval guard and grounded-answer behavior.

---

# Clean Index Verification

The final verified local index contains:

```text
RECORD COUNT: 2
DOCUMENT IDS: 1 unique document ID
CHUNK IDS: [0, 1]
```

This confirms the final verification run contains one uploaded document with two indexed chunks rather than duplicate uploads.

---

# Project Structure

```text
Task_4_DocuMind_RAG_GEMINI_FINAL/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   ├── app/
│   │   ├── chunker.py
│   │   ├── config.py
│   │   ├── embeddings.py
│   │   ├── llm.py
│   │   ├── loaders.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── vector_store.py
│   │
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
│
├── data/
│
├── docs/
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
│
├── scripts/
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── LICENSE
├── pyproject.toml
├── README.md
└── sample_document.txt
```

---

# Deliverables

### Backend

```text
backend/
```

FastAPI backend containing:

- Document processing
- Chunking
- Embeddings
- FAISS vector search
- Retrieval
- Gemini integration
- API endpoints
- Automated tests

### Frontend

```text
frontend/
```

React/Vite document Q&A interface.

### Documentation

```text
docs/
```

Project documentation and supporting submission material.

### Verification

```text
scripts/
```

Verification utilities and project validation helpers.

---

# GitHub Submission

Upload the **project source files** to GitHub.

Do **not** commit:

```text
.env
backend/.env
.venv/
backend/.venv/
node_modules/
.pytest_cache/
__pycache__/
*.pyc
data/index/
data/uploads/
dist/
```

The repository should contain configuration templates such as:

```text
.env.example
backend/.env.example
```

but these must contain placeholders rather than real API keys.

Example:

```env
GEMINI_API_KEY=YOUR_REAL_GEMINI_API_KEY
GEMINI_MODEL=gemini-2.5-flash
```

---

# Task 4 Verification Checklist

| Requirement | Status | Implementation |
|---|---|---|
| Understand RAG | Complete | Document-grounded retrieval + generation |
| Hallucination control | Complete | Evidence-only generation + insufficient-evidence guard |
| Document processing | Complete | PDF, DOCX, TXT, MD |
| Text chunking | Complete | Configurable size + overlap |
| Embeddings | Complete | `all-MiniLM-L6-v2` |
| Semantic similarity | Complete | Normalized embeddings + FAISS inner product |
| Vector database | Complete | Persistent FAISS + metadata |
| Retrieval | Complete | Top-K + similarity threshold + context budget |
| LLM integration | Complete | Google Gemini API |
| Grounded generation | Complete | Retrieved context supplied to Gemini |
| Document Q&A | Complete | React + FastAPI |
| Source evidence | Complete | Filename + chunk ID + score + text |
| Docker | Complete | Backend + frontend Docker configuration |
| Automated tests | Complete | Pytest + CI configuration |
| GitHub deliverable | Ready | Repository structure + documentation |
| LinkedIn deliverable | Ready | Submission documentation |

---

# Task 4 Completion Summary

DocuMind implements the required RAG learning objectives as a complete working application:

```text
Document
    ↓
Chunking
    ↓
Embeddings
    ↓
FAISS Vector Database
    ↓
Semantic Retrieval
    ↓
Retrieved Context
    ↓
Gemini
    ↓
Grounded Answer
    ↓
Source Evidence
```

The implementation demonstrates how retrieval can provide relevant external context to an LLM and reduce unsupported answers in document-based question answering.

**Task 4 — RAG, Embeddings & Vector Databases**
**Status: Implementation and verification complete.**