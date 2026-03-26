from app.adapters.embeddings.base import BaseEmbeddingsAdapter
from app.adapters.embeddings.openai_embeddings import OpenAiEmbeddingsAdapter
from app.adapters.embeddings.sentence_transformer_embeddings import SentenceTransformerEmbeddingsAdapter
from app.core.config import Settings
from app.core.exceptions import ValidationException


class EmbeddingService:
    def __init__(self, settings: Settings):
        self.adapter = self._build_adapter(settings)

    def _build_adapter(self, settings: Settings) -> BaseEmbeddingsAdapter:
        if settings.openai_api_key and settings.embedding_provider == "openai":
            return OpenAiEmbeddingsAdapter(api_key=settings.openai_api_key, model=settings.openai_embedding_model)
        return SentenceTransformerEmbeddingsAdapter(model_name=settings.sentence_transformer_model)

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            raise ValidationException("No texts were provided for embedding")
        return await self.adapter.embed_documents(texts)

    async def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise ValidationException("Prompt cannot be empty")
        return await self.adapter.embed_query(text)
