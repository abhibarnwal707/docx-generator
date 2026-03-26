import asyncio
from typing import Any

import chromadb
from chromadb.api.models.Collection import Collection

from app.adapters.vectorstores.base import BaseVectorStoreAdapter
from app.schemas.common import ChunkRecord, RetrievalMatch


class ChromaAdapter(BaseVectorStoreAdapter):
    def __init__(self, persist_directory: str, collection_name: str):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection: Collection = self.client.get_or_create_collection(name=collection_name)

    async def add_documents(self, chunks: list[ChunkRecord], embeddings: list[list[float]]) -> None:
        await asyncio.to_thread(self._add_documents_sync, chunks, embeddings)

    def _add_documents_sync(self, chunks: list[ChunkRecord], embeddings: list[list[float]]) -> None:
        ids = [f"{chunk.metadata.document_id}:{chunk.metadata.chunk_index}" for chunk in chunks]
        metadatas = [chunk.metadata.model_dump(mode="python") for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    async def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int,
        document_ids: list[str] | None = None,
    ) -> list[RetrievalMatch]:
        return await asyncio.to_thread(self._similarity_search_sync, query_embedding, top_k, document_ids)

    def _similarity_search_sync(
        self,
        query_embedding: list[float],
        top_k: int,
        document_ids: list[str] | None,
    ) -> list[RetrievalMatch]:
        where: dict[str, Any] | None = None
        if document_ids:
            where = {"document_id": {"$in": document_ids}}
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        matches: list[RetrievalMatch] = []
        for document, metadata, distance in zip(documents, metadatas, distances, strict=False):
            score = None if distance is None else max(0.0, 1.0 - float(distance))
            matches.append(RetrievalMatch(text=document, metadata=metadata or {}, score=score))
        return matches
