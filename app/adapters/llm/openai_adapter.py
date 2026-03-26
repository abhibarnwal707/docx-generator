from openai import AsyncOpenAI

from app.adapters.llm.base import BaseLlmAdapter
from app.schemas.common import RetrievalResult


class OpenAiLlmAdapter(BaseLlmAdapter):
    def __init__(self, api_key: str, model: str):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def generate_json(self, prompt: str, retrieval_result: RetrievalResult) -> str:
        response = await self.client.responses.create(model=self.model, input=prompt)
        return response.output_text

    async def repair_json(self, prompt: str, invalid_output: str) -> str:
        repair_prompt = (
            "Fix the following response so it is valid JSON for the required schema. "
            "Return JSON only.\n\n"
            f"Original prompt:\n{prompt}\n\n"
            f"Invalid response:\n{invalid_output}"
        )
        response = await self.client.responses.create(model=self.model, input=repair_prompt)
        return response.output_text
