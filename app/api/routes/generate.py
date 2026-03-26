from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.deps import get_docx_service, get_llm_service, get_prompt_service, get_retrieval_service
from app.schemas.generate import GenerateDocRequest, GeneratedDocumentPayload
from app.services.docx_service import DocxService
from app.services.llm_service import LlmService
from app.services.prompt_service import PromptService
from app.services.retrieval_service import RetrievalService

router = APIRouter(tags=["generation"])


@router.post("/generate-doc/", response_class=FileResponse)
async def generate_document(
    payload: GenerateDocRequest,
    retrieval_service: Annotated[RetrievalService, Depends(get_retrieval_service)],
    prompt_service: Annotated[PromptService, Depends(get_prompt_service)],
    llm_service: Annotated[LlmService, Depends(get_llm_service)],
    docx_service: Annotated[DocxService, Depends(get_docx_service)],
) -> FileResponse:
    retrieval_result = await retrieval_service.retrieve(
        prompt=payload.prompt,
        top_k=payload.top_k,
        document_ids=payload.document_ids,
    )
    prompt = prompt_service.build_generation_prompt(payload.prompt, retrieval_result)
    structured_document: GeneratedDocumentPayload = await llm_service.generate_structured_document(prompt, retrieval_result)
    generated_path = await docx_service.create_document(structured_document)
    return FileResponse(
        path=generated_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=generated_path.name,
    )
