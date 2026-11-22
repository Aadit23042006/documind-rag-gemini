# DocuMind RAG Backend

FastAPI backend for **Task 4 — RAG, Embeddings & Vector Databases**.

The backend implements the document question-answering pipeline:

**Document → Text Extraction → Chunking → Embeddings → FAISS Vector Database → Retrieval → Gemini LLM → Grounded Answer**

## Features

- FastAPI REST API
- Document upload and text processing
- Configurable text chunking with overlap
- Sentence Transformers embeddings
- FAISS vector database for semantic retrieval
- Retrieval-Augmented Generation (RAG)
- Gemini Developer API integration
- Grounded answers based on retrieved document context
- Relevance threshold to reduce unsupported answers
- Hallucination protection when relevant context is unavailable
- CORS configuration for the React/Vite frontend
- Automated backend tests with `pytest`

## Local Setup

From the `backend` directory:

```bash
python -m venv .venv
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

### Windows Command Prompt

```cmd
.venv\Scripts\activate
```

### Linux/macOS

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create:

```text
backend/.env
```

Set your Gemini API key:

```env
GEMINI_API_KEY=YOUR_REAL_GEMINI_API_KEY
```

The default Gemini model is:

```env
GEMINI_MODEL=gemini-2.5-flash
```

The project also supports a fallback Gemini model through:

```env
GEMINI_FALLBACK_MODEL=gemini-2.5-flash
```

For the complete environment-variable template, see:

```text
backend/.env.example
```

**Do not commit `backend/.env` or any file containing a real API key to GitHub.**

## Run the Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

## API Documentation

When the backend is running, FastAPI provides interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

The Swagger UI can be used to:

1. Upload a document.
2. Verify document indexing.
3. Ask questions about the uploaded document.
4. Inspect retrieved evidence.
5. Verify grounded responses.

## RAG Pipeline

The backend processes documents using the following pipeline:

```text
Document Upload
      ↓
Text Extraction
      ↓
Text Chunking
      ↓
Sentence Transformers Embeddings
      ↓
FAISS Vector Database
      ↓
Semantic Similarity Retrieval
      ↓
Relevant Context
      ↓
Gemini 2.5 Flash
      ↓
Grounded Answer
```

The embedding model used by the project is:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The vector database is:

```text
FAISS
```

The LLM is:

```text
Gemini 2.5 Flash
```

## Testing

Run the complete backend test suite:

```bash
pytest -q
```

The project tests cover the core backend functionality, including API behavior, document chunking, RAG flow, and vector-store behavior.

Tests are designed so that the automated test suite does not require a live Gemini API request for every test. Production/runtime question answering uses the configured Sentence Transformers embedding model and Gemini API.

A successful test run should report:

```text
6 passed
```

## Runtime Verification

After starting the backend, verify:

```text
GET /health
```

The health response should report:

```json
{
  "status": "ok",
  "llm_configured": true
}
```

After uploading a document, the `indexed_chunks` value should reflect the number of chunks created for the uploaded document.

## Grounded Question Answering

The RAG system retrieves relevant document chunks before sending context to Gemini.

For questions supported by the uploaded document, the response includes the generated answer and retrieved evidence.

For questions where sufficiently relevant information cannot be found, the system avoids inventing an answer and returns an indication that the information is unavailable in the uploaded documents.

This retrieval-grounding approach is intended to reduce hallucinations by constraining answers to information retrieved from the user's documents.

## Project Structure

```text
backend/
├── app/
│   ├── chunker.py
│   ├── config.py
│   ├── embeddings.py
│   ├── llm.py
│   ├── main.py
│   ├── schemas.py
│   └── vector_store.py
├── data/
│   └── index/
├── tests/
├── .env.example
├── Dockerfile
├── README.md
└── requirements.txt
```

The FAISS index under `data/index/` is runtime-generated data and should not be committed to the GitHub repository.

## Security

- Keep the real `GEMINI_API_KEY` in a local environment file.
- Do not commit `.env` files containing secrets.
- Use `.env.example` as the configuration template for other environments.
- Generated runtime data and local development artifacts are excluded through `.gitignore`.

## Production Notes

For production deployment, configure the required environment variables through the deployment platform's secret/environment configuration instead of committing secrets to source control.

The application uses configurable timeouts and retry handling for temporary Gemini API failures.

The application should be deployed with production-appropriate CORS, HTTPS, secret management, and runtime configuration.