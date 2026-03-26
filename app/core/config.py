from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Document Ingestion and Generation API"
    app_env: str = "local"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    debug: bool = True
    log_level: str = "INFO"
    openai_api_key: str | None = None
    openai_embedding_model: str = "text-embedding-3-small"
    openai_chat_model: str = "gpt-4o-mini"
    embedding_provider: str = "sentence_transformer"
    llm_provider: str = "mock"
    sentence_transformer_model: str = "all-MiniLM-L6-v2"
    chroma_collection_name: str = "document_chunks"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_context_chunks: int = 8
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent

    @property
    def data_dir(self) -> Path:
        return self.base_dir / "data"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def generated_dir(self) -> Path:
        return self.data_dir / "generated"

    @property
    def jobs_dir(self) -> Path:
        return self.data_dir / "jobs"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"

    @property
    def document_registry_path(self) -> Path:
        return self.data_dir / "documents.json"

    def ensure_directories(self) -> None:
        for path in [self.data_dir, self.raw_dir, self.generated_dir, self.jobs_dir, self.chroma_dir]:
            path.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
