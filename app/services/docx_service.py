from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

from app.core.config import Settings
from app.schemas.generate import GeneratedDocumentPayload
from app.services.chart_service import ChartService


class DocxService:
    def __init__(self, settings: Settings, chart_service: ChartService):
        self.generated_dir = settings.generated_dir
        self.chart_service = chart_service

    async def create_document(self, payload: GeneratedDocumentPayload) -> Path:
        self.generated_dir.mkdir(parents=True, exist_ok=True)
        file_name = f"generated_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.docx"
        file_path = self.generated_dir / file_name
        document = Document()

        title = document.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title.add_run(payload.title)
        title_run.bold = True

        for section in payload.sections:
            document.add_heading(section.heading, level=1)
            document.add_paragraph(section.content)
            for bullet in section.bullets:
                document.add_paragraph(bullet, style="List Bullet")

        for table_payload in payload.tables:
            document.add_heading(table_payload.title, level=2)
            if not table_payload.headers:
                continue
            table = document.add_table(rows=1, cols=len(table_payload.headers))
            table.style = "Table Grid"
            for index, header in enumerate(table_payload.headers):
                table.rows[0].cells[index].text = header
            for row in table_payload.rows:
                cells = table.add_row().cells
                for index, value in enumerate(row[: len(table_payload.headers)]):
                    cells[index].text = value

        chart_paths: list[Path] = []
        for chart_payload in payload.charts:
            document.add_heading(chart_payload.title, level=2)
            chart_path = await self.chart_service.build_chart(chart_payload, self.generated_dir)
            chart_paths.append(chart_path)
            document.add_picture(str(chart_path), width=Inches(6))

        document.save(file_path)

        for chart_path in chart_paths:
            chart_path.unlink(missing_ok=True)

        return file_path
