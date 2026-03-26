from app.adapters.vectorstores.base import BaseVectorStoreAdapter
from app.adapters.vectorstores.chroma_adapter import ChromaAdapter
from app.core.config import Settings
from app.schemas.common import ChunkRecord, RetrievalMatch


class VectorStoreService:
    def __init__(self, settings: Settings):
        self.adapter: BaseVectorStoreAdapter = ChromaAdapter(
            persist_directory=str(settings.chroma_dir),
            collection_name=settings.chroma_collection_name,
        )

    async def add_chunks(self, chunks: list[ChunkRecord], embeddings: list[list[float]]) -> None:
        await self.adapter.add_documents(chunks=chunks, embeddings=embeddings)

    async def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int,
        document_ids: list[str] | None = None,
    ) -> list[RetrievalMatch]:
        return await self.adapter.similarity_search(query_embedding=query_embedding, top_k=top_k, document_ids=document_ids)
