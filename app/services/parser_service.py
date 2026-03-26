from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.core.exceptions import ValidationException
from app.schemas.common import ParsedBlock


class ParserService:
    async def parse(self, file_path: Path) -> list[ParsedBlock]:
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            return self._parse_pdf(file_path)
        if suffix == ".docx":
            return self._parse_docx(file_path)
        if suffix == ".txt":
            return self._parse_txt(file_path)
        raise ValidationException(f"Unsupported file type: {suffix}")

    def _parse_pdf(self, file_path: Path) -> list[ParsedBlock]:
        reader = PdfReader(str(file_path))
        blocks: list[ParsedBlock] = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                blocks.append(ParsedBlock(text=text, metadata={"page": index, "source": file_path.name}))
        return blocks

    def _parse_docx(self, file_path: Path) -> list[ParsedBlock]:
        document = DocxDocument(str(file_path))
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        content = "\n".join(paragraphs)
        return [ParsedBlock(text=content, metadata={"page": 1, "source": file_path.name})] if content else []

    def _parse_txt(self, file_path: Path) -> list[ParsedBlock]:
        text = file_path.read_text(encoding="utf-8").strip()
        return [ParsedBlock(text=text, metadata={"page": 1, "source": file_path.name})] if text else []
