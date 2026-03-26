from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ParsedBlock(BaseSchema):
    text: str
    metadata: dict[str, Any]


class ChunkMetadata(BaseSchema):
    document_id: str
    filename: str
    page: int | None = None
    chunk_index: int
    source: str


class ChunkRecord(BaseSchema):
    text: str
    metadata: ChunkMetadata


class RetrievalMatch(BaseSchema):
    text: str
    metadata: dict[str, Any]
    score: float | None = None


class RetrievalResult(BaseSchema):
    query: str
    matches: list[RetrievalMatch] = Field(default_factory=list)
    context: str


class DocumentRegistryEntry(BaseSchema):
    document_id: str
    filename: str
    path: str
    uploaded_at: datetime
