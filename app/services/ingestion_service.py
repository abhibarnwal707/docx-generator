from pathlib import Path

from fastapi import BackgroundTasks, UploadFile

from app.core.config import Settings
from app.core.exceptions import ProcessingException, ValidationException
from app.core.logging import get_logger
from app.schemas.jobs import JobDocumentStatus
from app.schemas.upload import UploadDocumentResponse, UploadResponse
from app.services.chunking_service import ChunkingService
from app.services.document_registry_service import DocumentRegistryService
from app.services.embedding_service import EmbeddingService
from app.services.job_service import JobService
from app.services.parser_service import ParserService
from app.services.vector_store_service import VectorStoreService
from app.utils.file_utils import sanitize_filename
from app.utils.id_utils import generate_uuid
from app.utils.time_utils import utc_now

logger = get_logger(__name__)


class IngestionService:
    allowed_extensions = {".pdf", ".docx", ".txt"}

    def __init__(
        self,
        settings: Settings,
        parser_service: ParserService,
        chunking_service: ChunkingService,
        embedding_service: EmbeddingService,
        vector_store_service: VectorStoreService,
        job_service: JobService,
        document_registry_service: DocumentRegistryService,
    ):
        self.settings = settings
        self.parser_service = parser_service
        self.chunking_service = chunking_service
        self.embedding_service = embedding_service
        self.vector_store_service = vector_store_service
        self.job_service = job_service
        self.document_registry_service = document_registry_service

    async def enqueue_upload(self, files: list[UploadFile], background_tasks: BackgroundTasks) -> UploadResponse:
        if not files:
            raise ValidationException("At least one file is required")

        saved_files: list[tuple[str, str, Path]] = []
        response_documents: list[UploadDocumentResponse] = []
        job_documents: list[JobDocumentStatus] = []
        job_id = generate_uuid()

        for upload in files:
            filename = sanitize_filename(upload.filename or "uploaded_file")
            if Path(filename).suffix.lower() not in self.allowed_extensions:
                raise ValidationException(f"Unsupported file type for '{filename}'")

            document_id = generate_uuid()
            destination = self.settings.raw_dir / f"{document_id}_{filename}"
            destination.write_bytes(await upload.read())
            saved_files.append((document_id, filename, destination))
            response_documents.append(UploadDocumentResponse(document_id=document_id, filename=filename))
            job_documents.append(JobDocumentStatus(document_id=document_id, filename=filename, status="pending"))
            self.document_registry_service.register(document_id=document_id, filename=filename, path=str(destination))

        self.job_service.create_job(job_id=job_id, documents=job_documents)
        background_tasks.add_task(self.process_job, job_id, saved_files)
        return UploadResponse(
            status="processing",
            job_id=job_id,
            documents=response_documents,
            created_at=utc_now(),
        )

    async def process_job(self, job_id: str, files: list[tuple[str, str, Path]]) -> None:
        self.job_service.update_job_status(job_id, "processing")
        for document_id, filename, file_path in files:
            try:
                self.job_service.update_document_status(job_id, document_id, "processing")
                parsed_blocks = await self.parser_service.parse(file_path)
                if not parsed_blocks:
                    raise ProcessingException(f"No content extracted from '{filename}'")
                chunks = await self.chunking_service.chunk(
                    parsed_blocks=parsed_blocks,
                    document_id=document_id,
                    filename=filename,
                )
                embeddings = await self.embedding_service.embed_documents([chunk.text for chunk in chunks])
                await self.vector_store_service.add_chunks(chunks=chunks, embeddings=embeddings)
                self.job_service.update_document_status(job_id, document_id, "completed")
                logger.info("Ingestion completed for document_id=%s filename=%s", document_id, filename)
            except Exception as exc:
                logger.exception("Ingestion failed for document_id=%s filename=%s", document_id, filename)
                self.job_service.update_job_status(job_id, "processing", str(exc))
                self.job_service.update_document_status(job_id, document_id, "failed", str(exc))
        self.job_service.mark_job_from_documents(job_id)
