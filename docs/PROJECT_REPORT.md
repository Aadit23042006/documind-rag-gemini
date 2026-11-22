# Task 4 Project Report — DocuMind RAG

## 1. Problem
LLMs can hallucinate when they answer from model memory. The project solves this by retrieving semantically relevant passages from a private document collection and supplying those passages as bounded context to the LLM.

## 2. RAG flow
**Document → Chunking → Embeddings → Vector DB → Retrieval → LLM → Answer**

### Document processing
The backend extracts text from PDF, DOCX, TXT and Markdown files.

### Chunking
Long documents are split into overlapping chunks. Overlap reduces the chance that a useful fact is cut between two chunks. Chunk size and overlap are environment-configurable.

### Embeddings
Sentence Transformers converts each chunk and user question into normalized dense vectors. Similar meaning is represented by nearby vectors.

### Vector database
FAISS stores the vectors for fast similarity search. Metadata is persisted alongside the index so each result can be traced back to its document and chunk.

### Retrieval
The query is embedded and searched against FAISS. Top-K candidates are filtered by a similarity threshold before context assembly.

### Generation
The retrieved evidence is inserted into a strict system prompt instructing the LLM not to invent facts and to state when evidence is insufficient.

### Answer transparency
The API returns the generated answer and the exact retrieved evidence metadata, including filename, chunk number and similarity score.

## 3. Hallucination controls
1. Retrieval threshold rejects weak matches.
2. Context is bounded to prevent uncontrolled prompt growth.
3. System prompt requires evidence-only answers.
4. Missing API configuration is reported honestly rather than simulated.
5. Source chunks are returned for user verification.

## 4. Future improvements
- Hybrid BM25 + dense retrieval.
- Cross-encoder reranking.
- OCR for scanned PDFs.
- Document deletion/versioning.
- Per-user vector namespaces and authentication.
- Retrieval evaluation dataset with Recall@K and MRR.
