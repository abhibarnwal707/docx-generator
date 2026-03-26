from datetime import datetime

from app.schemas.common import BaseSchema


class UploadDocumentResponse(BaseSchema):
    document_id: str
    filename: str


class UploadResponse(BaseSchema):
    status: str
    job_id: str
    documents: list[UploadDocumentResponse]
    created_at: datetime
