from datetime import datetime

from app.schemas.common import BaseSchema


class JobDocumentStatus(BaseSchema):
    document_id: str
    filename: str
    status: str
    error: str | None = None


class JobStatusResponse(BaseSchema):
    job_id: str
    status: str
    created_at: datetime
    updated_at: datetime
    documents: list[JobDocumentStatus]
    error: str | None = None
