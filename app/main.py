from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.documents import router as documents_router
from app.api.routes.generate import router as generate_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.upload import router as upload_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.services.document_registry_service import DocumentRegistryService
from app.services.job_service import JobService
from app.services.vector_store_service import VectorStoreService

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.ensure_directories()
    JobService(settings.jobs_dir)
    DocumentRegistryService(settings.document_registry_path)
    VectorStoreService(settings)
    logger.info("Application startup completed")
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(upload_router)
app.include_router(generate_router)
app.include_router(jobs_router)
app.include_router(documents_router)
