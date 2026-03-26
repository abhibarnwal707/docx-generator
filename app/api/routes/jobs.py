from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_job_service
from app.schemas.jobs import JobStatusResponse
from app.services.job_service import JobService

router = APIRouter(tags=["jobs"])


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    job_service: Annotated[JobService, Depends(get_job_service)],
) -> JobStatusResponse:
    return job_service.get_job(job_id)
