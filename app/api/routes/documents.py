from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_document_registry_service
from app.schemas.common import DocumentRegistryEntry
from app.services.document_registry_service import DocumentRegistryService

router = APIRouter(tags=["documents"])


@router.get("/documents/", response_model=list[DocumentRegistryEntry])
async def list_documents(
    document_registry_service: Annotated[DocumentRegistryService, Depends(get_document_registry_service)],
) -> list[DocumentRegistryEntry]:
    return document_registry_service.list_documents()
