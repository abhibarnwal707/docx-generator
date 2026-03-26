from abc import ABC, abstractmethod

from app.schemas.common import RetrievalResult


class BaseLlmAdapter(ABC):
    @abstractmethod
    async def generate_json(self, prompt: str, retrieval_result: RetrievalResult) -> str:
        raise NotImplementedError

    @abstractmethod
    async def repair_json(self, prompt: str, invalid_output: str) -> str:
        raise NotImplementedError
