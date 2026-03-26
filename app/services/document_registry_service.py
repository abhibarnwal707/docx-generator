from pathlib import Path

from app.schemas.common import DocumentRegistryEntry
from app.utils.json_utils import read_json_file, write_json_file
from app.utils.time_utils import utc_now


class DocumentRegistryService:
    def __init__(self, registry_path: Path):
        self.registry_path = registry_path
        if not self.registry_path.exists():
            write_json_file(self.registry_path, [])

    def list_documents(self) -> list[DocumentRegistryEntry]:
        payload = read_json_file(self.registry_path) or []
        return [DocumentRegistryEntry.model_validate(item) for item in payload]

    def register(self, document_id: str, filename: str, path: str) -> DocumentRegistryEntry:
        entries = self.list_documents()
        entry = DocumentRegistryEntry(
            document_id=document_id,
            filename=filename,
            path=path,
            uploaded_at=utc_now(),
        )
        write_json_file(
            self.registry_path,
            [*([item.model_dump(mode="json") for item in entries]), entry.model_dump(mode="json")],
        )
        return entry
