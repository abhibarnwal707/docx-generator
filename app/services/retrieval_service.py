from app.core.config import Settings
from app.schemas.common import RetrievalResult
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class RetrievalService:
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store_service: VectorStoreService,
        settings: Settings,
    ):
        self.embedding_service = embedding_service
        self.vector_store_service = vector_store_service
        self.settings = settings

    async def retrieve(self, prompt: str, top_k: int, document_ids: list[str] | None = None) -> RetrievalResult:
        query_embedding = await self.embedding_service.embed_query(prompt)
        matches = await self.vector_store_service.similarity_search(
            query_embedding=query_embedding,
            top_k=min(top_k, self.settings.max_context_chunks),
            document_ids=document_ids,
        )
        context = "\n\n".join(
            [
                f"Source: {match.metadata.get('filename', 'unknown')} | "
                f"Page: {match.metadata.get('page', 'n/a')} | "
                f"Chunk: {match.metadata.get('chunk_index', 'n/a')}\n{match.text}"
                for match in matches
            ]
        )
        return RetrievalResult(query=prompt, matches=matches, context=context)
