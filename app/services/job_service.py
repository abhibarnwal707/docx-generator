from pathlib import Path

from app.core.exceptions import NotFoundException
from app.schemas.jobs import JobDocumentStatus, JobStatusResponse
from app.utils.json_utils import read_json_file, write_json_file
from app.utils.time_utils import utc_now


class JobService:
    def __init__(self, jobs_dir: Path):
        self.jobs_dir = jobs_dir
        self.jobs_dir.mkdir(parents=True, exist_ok=True)

    def _job_path(self, job_id: str) -> Path:
        return self.jobs_dir / f"{job_id}.json"

    def create_job(self, job_id: str, documents: list[JobDocumentStatus]) -> JobStatusResponse:
        now = utc_now()
        job = JobStatusResponse(
            job_id=job_id,
            status="pending",
            created_at=now,
            updated_at=now,
            documents=documents,
            error=None,
        )
        write_json_file(self._job_path(job_id), job.model_dump(mode="json"))
        return job

    def get_job(self, job_id: str) -> JobStatusResponse:
        payload = read_json_file(self._job_path(job_id))
        if payload is None:
            raise NotFoundException(f"Job '{job_id}' was not found")
        return JobStatusResponse.model_validate(payload)

    def update_job_status(self, job_id: str, status: str, error: str | None = None) -> JobStatusResponse:
        job = self.get_job(job_id)
        updated = job.model_copy(update={"status": status, "updated_at": utc_now(), "error": error})
        write_json_file(self._job_path(job_id), updated.model_dump(mode="json"))
        return updated

    def update_document_status(
        self,
        job_id: str,
        document_id: str,
        status: str,
        error: str | None = None,
    ) -> JobStatusResponse:
        job = self.get_job(job_id)
        documents = [
            document.model_copy(update={"status": status, "error": error})
            if document.document_id == document_id
            else document
            for document in job.documents
        ]
        updated = job.model_copy(update={"documents": documents, "updated_at": utc_now()})
        write_json_file(self._job_path(job_id), updated.model_dump(mode="json"))
        return updated

    def mark_job_from_documents(self, job_id: str) -> JobStatusResponse:
        job = self.get_job(job_id)
        statuses = {document.status for document in job.documents}
        final_status = "completed"
        if "failed" in statuses:
            final_status = "failed"
        elif {"pending", "processing"} & statuses:
            final_status = "processing"
        return self.update_job_status(job_id, final_status, job.error)
