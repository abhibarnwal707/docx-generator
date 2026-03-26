from functools import lru_cache

from app.core.config import Settings, get_settings
from app.services.chart_service import ChartService
from app.services.chunking_service import ChunkingService
from app.services.docx_service import DocxService
from app.services.document_registry_service import DocumentRegistryService
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.job_service import JobService
from app.services.llm_service import LlmService
from app.services.parser_service import ParserService
from app.services.prompt_service import PromptService
from app.services.retrieval_service import RetrievalService
from app.services.vector_store_service import VectorStoreService


@lru_cache(maxsize=1)
def get_job_service() -> JobService:
    return JobService(get_settings().jobs_dir)


@lru_cache(maxsize=1)
def get_document_registry_service() -> DocumentRegistryService:
    return DocumentRegistryService(get_settings().document_registry_path)


@lru_cache(maxsize=1)
def get_vector_store_service() -> VectorStoreService:
    return VectorStoreService(get_settings())


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache(maxsize=1)
def get_parser_service() -> ParserService:
    return ParserService()


@lru_cache(maxsize=1)
def get_chunking_service() -> ChunkingService:
    settings = get_settings()
    return ChunkingService(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap)


@lru_cache(maxsize=1)
def get_prompt_service() -> PromptService:
    return PromptService()


@lru_cache(maxsize=1)
def get_chart_service() -> ChartService:
    return ChartService()


@lru_cache(maxsize=1)
def get_docx_service() -> DocxService:
    return DocxService(get_settings(), get_chart_service())


@lru_cache(maxsize=1)
def get_llm_service() -> LlmService:
    return LlmService(get_settings())


@lru_cache(maxsize=1)
def get_retrieval_service() -> RetrievalService:
    return RetrievalService(
        embedding_service=get_embedding_service(),
        vector_store_service=get_vector_store_service(),
        settings=get_settings(),
    )


@lru_cache(maxsize=1)
def get_ingestion_service() -> IngestionService:
    return IngestionService(
        settings=get_settings(),
        parser_service=get_parser_service(),
        chunking_service=get_chunking_service(),
        embedding_service=get_embedding_service(),
        vector_store_service=get_vector_store_service(),
        job_service=get_job_service(),
        document_registry_service=get_document_registry_service(),
    )


def get_app_settings() -> Settings:
    return get_settings()
