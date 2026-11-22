import pytest

import app.main as main


def test_rag_flow_without_external_llm(monkeypatch, tmp_path):
    monkeypatch.setattr(main.settings, "index_dir", str(tmp_path / "index"))
    monkeypatch.setattr(main, "store", main.VectorStore(str(tmp_path / "index")))
    monkeypatch.setattr(main.settings, "embedding_model", "test-model")
    monkeypatch.setattr(
        main,
        "embed",
        lambda texts, model_name: __import__("numpy").array([[1.0, 0.0] for _ in texts], dtype="float32"),
    )
    monkeypatch.setattr(main, "generate_answer", lambda q, c: ("Grounded test answer", True))

    doc = tmp_path / "demo.txt"
    doc.write_text("RAG retrieves relevant context before an LLM generates an answer.", encoding="utf-8")
    document_id, chunks = main.ingest(doc, "demo.txt")
    assert document_id
    assert chunks >= 1

    response = main.ask(main.AskRequest(question="What does RAG do?", top_k=1))
    assert response.grounded is True
    assert response.retrieved_chunks == 1
    assert response.sources[0].filename == "demo.txt"


def test_llm_provider_is_gemini():
    from app.config import settings
    assert hasattr(settings, "gemini_api_key")
    assert hasattr(settings, "gemini_model")
    assert settings.gemini_model
