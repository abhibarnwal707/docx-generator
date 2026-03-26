from pydantic import ValidationError

from app.adapters.llm.base import BaseLlmAdapter
from app.adapters.llm.mock_adapter import MockLlmAdapter
from app.adapters.llm.openai_adapter import OpenAiLlmAdapter
from app.core.config import Settings
from app.core.exceptions import ProcessingException
from app.schemas.common import RetrievalResult
from app.schemas.generate import GeneratedDocumentPayload
from app.utils.json_utils import load_json_string


class LlmService:
    def __init__(self, settings: Settings):
        self.adapter = self._build_adapter(settings)

    def _build_adapter(self, settings: Settings) -> BaseLlmAdapter:
        if settings.openai_api_key and settings.llm_provider == "openai":
            return OpenAiLlmAdapter(api_key=settings.openai_api_key, model=settings.openai_chat_model)
        return MockLlmAdapter()

    async def generate_structured_document(
        self,
        prompt: str,
        retrieval_result: RetrievalResult,
    ) -> GeneratedDocumentPayload:
        output = await self.adapter.generate_json(prompt=prompt, retrieval_result=retrieval_result)
        try:
            return GeneratedDocumentPayload.model_validate(load_json_string(output))
        except (ValueError, ValidationError) as first_error:
            repaired = await self.adapter.repair_json(prompt=prompt, invalid_output=output)
            try:
                return GeneratedDocumentPayload.model_validate(load_json_string(repaired))
            except (ValueError, ValidationError) as second_error:
                raise ProcessingException(
                    "Failed to generate valid structured JSON",
                    details={"first_error": str(first_error), "second_error": str(second_error)},
                ) from second_error
