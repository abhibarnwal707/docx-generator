from abc import ABC, abstractmethod

from app.schemas.common import ChunkRecord, RetrievalMatch


class BaseVectorStoreAdapter(ABC):
    @abstractmethod
    async def add_documents(self, chunks: list[ChunkRecord], embeddings: list[list[float]]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int,
        document_ids: list[str] | None = None,
    ) -> list[RetrievalMatch]:
        raise NotImplementedError
