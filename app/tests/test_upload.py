from datetime import UTC, datetime
from io import BytesIO

from fastapi.testclient import TestClient

from app.api import deps
from app.main import app
from app.schemas.jobs import JobDocumentStatus, JobStatusResponse
from app.schemas.upload import UploadDocumentResponse, UploadResponse

client = TestClient(app)


class StubIngestionService:
    async def enqueue_upload(self, files, background_tasks) -> UploadResponse:
        return UploadResponse(
            status="processing",
            job_id="job-123",
            documents=[UploadDocumentResponse(document_id="doc-1", filename="sample.txt")],
            created_at=datetime.now(UTC),
        )


class StubJobService:
    def get_job(self, job_id: str) -> JobStatusResponse:
        return JobStatusResponse(
            job_id=job_id,
            status="completed",
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            documents=[JobDocumentStatus(document_id="doc-1", filename="sample.txt", status="completed")],
            error=None,
        )


def test_upload_endpoint_accepts_files() -> None:
    app.dependency_overrides[deps.get_ingestion_service] = lambda: StubIngestionService()
    app.dependency_overrides[deps.get_job_service] = lambda: StubJobService()
    response = client.post(
        "/upload/",
        files={"files": ("sample.txt", BytesIO(b"content"), "text/plain")},
    )
    app.dependency_overrides.clear()
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "processing"
    assert payload["documents"][0]["filename"] == "sample.txt"
