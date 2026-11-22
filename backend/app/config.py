from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "DocuMind RAG"
    app_version: str = "1.0.0"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    data_dir: str = str(BASE_DIR / "data")
    index_dir: str = str(BASE_DIR / "data" / "index")

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    chunk_size: int = 700
    chunk_overlap: int = 120
    top_k: int = 5
    similarity_threshold: float = 0.20

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_fallback_model: str = "gemini-2.5-flash"

    llm_connect_timeout_seconds: float = 10.0
    llm_read_timeout_seconds: float = 90.0
    llm_write_timeout_seconds: float = 30.0
    llm_pool_timeout_seconds: float = 10.0

    llm_max_retries: int = 3
    llm_retry_base_delay_seconds: float = 2.0

    max_context_chars: int = 12000
    max_upload_bytes: int = 10_000_000

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()