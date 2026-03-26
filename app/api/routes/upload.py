from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile

from app.api.deps import get_ingestion_service, get_job_service
from app.schemas.jobs import JobStatusResponse
from app.schemas.upload import UploadResponse
from app.services.ingestion_service import IngestionService
from app.services.job_service import JobService

router = APIRouter(tags=["upload"])


@router.post("/upload/", response_model=UploadResponse | JobStatusResponse)
async def upload_documents(
    background_tasks: BackgroundTasks,
    ingestion_service: Annotated[IngestionService, Depends(get_ingestion_service)],
    job_service: Annotated[JobService, Depends(get_job_service)],
    files: Annotated[list[UploadFile] | None, File(default=None)] = None,
    job_id: Annotated[str | None, Form(default=None)] = None,
) -> UploadResponse | JobStatusResponse:
    if job_id:
        return job_service.get_job(job_id)
    return await ingestion_service.enqueue_upload(files=files or [], background_tasks=background_tasks)
