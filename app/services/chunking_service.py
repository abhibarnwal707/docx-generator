from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.schemas.common import ChunkMetadata, ChunkRecord, ParsedBlock


class ChunkingService:
    def __init__(self, chunk_size: int, chunk_overlap: int):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    async def chunk(
        self,
        parsed_blocks: list[ParsedBlock],
        document_id: str,
        filename: str,
    ) -> list[ChunkRecord]:
        chunks: list[ChunkRecord] = []
        chunk_index = 0
        for block in parsed_blocks:
            for text in self.splitter.split_text(block.text):
                chunks.append(
                    ChunkRecord(
                        text=text,
                        metadata=ChunkMetadata(
                            document_id=document_id,
                            filename=filename,
                            page=block.metadata.get("page"),
                            chunk_index=chunk_index,
                            source=block.metadata.get("source", filename),
                        ),
                    )
                )
                chunk_index += 1
        return chunks
