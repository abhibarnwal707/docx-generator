from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.api import deps
from app.main import app
from app.schemas.jobs import JobDocumentStatus, JobStatusResponse

client = TestClient(app)


class StubJobService:
    def get_job(self, job_id: str) -> JobStatusResponse:
        return JobStatusResponse(
            job_id=job_id,
            status="completed",
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            documents=[JobDocumentStatus(document_id="doc-1", filename="report.pdf", status="completed")],
            error=None,
        )


def test_upload_endpoint_can_check_job_status() -> None:
    app.dependency_overrides[deps.get_job_service] = lambda: StubJobService()
    response = client.post("/upload/", data={"job_id": "job-123"})
    app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["job_id"] == "job-123"
