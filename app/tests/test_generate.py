from pathlib import Path

from fastapi.testclient import TestClient

from app.api import deps
from app.main import app
from app.schemas.common import RetrievalMatch, RetrievalResult
from app.schemas.generate import GeneratedDocumentPayload, SectionPayload

client = TestClient(app)


class StubRetrievalService:
    async def retrieve(self, prompt: str, top_k: int, document_ids: list[str] | None = None) -> RetrievalResult:
        return RetrievalResult(
            query=prompt,
            context="Source: sample.txt | Page: 1 | Chunk: 0\nRevenue increased from 100 to 120.",
            matches=[
                RetrievalMatch(
                    text="Revenue increased from 100 to 120.",
                    metadata={"filename": "sample.txt", "page": 1, "chunk_index": 0, "document_id": "doc-1"},
                    score=0.98,
                )
            ],
        )


class StubPromptService:
    def build_generation_prompt(self, user_prompt: str, retrieval_result: RetrievalResult) -> str:
        return "prompt"


class StubLlmService:
    async def generate_structured_document(
        self,
        prompt: str,
        retrieval_result: RetrievalResult,
    ) -> GeneratedDocumentPayload:
        return GeneratedDocumentPayload(
            title="Generated Report",
            sections=[SectionPayload(heading="Summary", content="A concise summary", bullets=["Point 1"])],
            tables=[],
            charts=[],
        )


class StubDocxService:
    async def create_document(self, payload: GeneratedDocumentPayload) -> Path:
        path = Path("C:/Users/abhib/OneDrive/Documents/New project/app/data/generated/test_generated.docx")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"docx")
        return path


def test_generate_doc_returns_file() -> None:
    app.dependency_overrides[deps.get_retrieval_service] = lambda: StubRetrievalService()
    app.dependency_overrides[deps.get_prompt_service] = lambda: StubPromptService()
    app.dependency_overrides[deps.get_llm_service] = lambda: StubLlmService()
    app.dependency_overrides[deps.get_docx_service] = lambda: StubDocxService()
    response = client.post("/generate-doc/", json={"prompt": "Generate a short report", "top_k": 3})
    app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
