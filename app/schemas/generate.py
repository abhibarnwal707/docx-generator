from typing import Literal

from pydantic import Field, field_validator

from app.schemas.common import BaseSchema, RetrievalResult


class GenerateDocRequest(BaseSchema):
    prompt: str = Field(min_length=5)
    document_ids: list[str] | None = None
    top_k: int = Field(default=5, ge=1, le=20)


class SectionPayload(BaseSchema):
    heading: str
    content: str
    bullets: list[str] = Field(default_factory=list)


class TablePayload(BaseSchema):
    title: str
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)


class ChartPayload(BaseSchema):
    type: Literal["bar", "line"]
    title: str
    x_label: str
    y_label: str
    x: list[str] = Field(default_factory=list)
    y: list[float] = Field(default_factory=list)

    @field_validator("y", mode="after")
    @classmethod
    def validate_axis_lengths(cls, values: list[float], info):
        x_values = info.data.get("x", [])
        if x_values and len(values) != len(x_values):
            raise ValueError("x and y must have the same number of points")
        return values


class GeneratedDocumentPayload(BaseSchema):
    title: str
    sections: list[SectionPayload] = Field(default_factory=list)
    tables: list[TablePayload] = Field(default_factory=list)
    charts: list[ChartPayload] = Field(default_factory=list)


class LlmGenerationRequest(BaseSchema):
    prompt: str
    retrieval_result: RetrievalResult
