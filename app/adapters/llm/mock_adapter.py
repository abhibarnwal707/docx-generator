import json

from app.adapters.llm.base import BaseLlmAdapter
from app.schemas.common import RetrievalResult


class MockLlmAdapter(BaseLlmAdapter):
    async def generate_json(self, prompt: str, retrieval_result: RetrievalResult) -> str:
        section_content = retrieval_result.matches[0].text[:900] if retrieval_result.matches else "No supporting context was available."
        bullets = [match.text[:120].replace("\n", " ") for match in retrieval_result.matches[:3]]
        payload = {
            "title": "Generated Knowledge Report",
            "sections": [
                {
                    "heading": "Summary",
                    "content": section_content,
                    "bullets": bullets,
                }
            ],
            "tables": [
                {
                    "title": "Retrieved Sources",
                    "headers": ["Filename", "Page", "Score"],
                    "rows": [
                        [
                            str(match.metadata.get("filename", "unknown")),
                            str(match.metadata.get("page", "n/a")),
                            f"{(match.score or 0.0):.2f}",
                        ]
                        for match in retrieval_result.matches[:5]
                    ],
                }
            ],
            "charts": [],
        }
        return json.dumps(payload)

    async def repair_json(self, prompt: str, invalid_output: str) -> str:
        return invalid_output
