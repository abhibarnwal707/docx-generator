import asyncio

from sentence_transformers import SentenceTransformer

from app.adapters.embeddings.base import BaseEmbeddingsAdapter


class SentenceTransformerEmbeddingsAdapter(BaseEmbeddingsAdapter):
    def __init__(self, model_name: str):
        self.model = SentenceTransformer(model_name)

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(self._encode_many, texts)

    async def embed_query(self, text: str) -> list[float]:
        return await asyncio.to_thread(self._encode_one, text)

    def _encode_many(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def _encode_one(self, text: str) -> list[float]:
        return self.model.encode(text, normalize_embeddings=True).tolist()
