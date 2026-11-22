# DocuMind Demo Document

DocuMind is a Retrieval-Augmented Generation demonstration project. Its pipeline is Document → Chunking → Embeddings → Vector DB → Retrieval → LLM → Answer.

RAG helps reduce hallucinations by retrieving relevant evidence before generation. Embeddings represent text as dense vectors so semantically similar questions and passages can be matched even when they use different words.

Chunk overlap helps preserve context across boundaries. FAISS is used for persistent vector similarity search in this project. Retrieved chunks are returned with filename, chunk number and similarity score so users can inspect the evidence.
