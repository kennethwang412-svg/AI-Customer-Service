from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import KnowledgeChunk, KnowledgeDocument


class KnowledgeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_documents(self) -> list[KnowledgeDocument]:
        result = await self.db.execute(
            select(KnowledgeDocument)
            .options(selectinload(KnowledgeDocument.chunks))
            .order_by(KnowledgeDocument.uploaded_at.desc())
        )
        return list(result.scalars().all())

    async def get_document(self, document_id: str) -> KnowledgeDocument | None:
        result = await self.db.execute(
            select(KnowledgeDocument)
            .where(KnowledgeDocument.id == document_id)
            .options(selectinload(KnowledgeDocument.chunks))
        )
        return result.scalar_one_or_none()

    async def count_all(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(KnowledgeDocument))
        return int(result.scalar_one() or 0)

    async def count_by_status(self, status: str) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(KnowledgeDocument).where(KnowledgeDocument.status == status)
        )
        return int(result.scalar_one() or 0)

    async def create_document(
        self,
        *,
        document_id: str,
        title: str,
        content: str,
        uploader: str,
        tags: str,
        status: str,
        source_type: str = "markdown",
    ) -> KnowledgeDocument:
        document = KnowledgeDocument(
            id=document_id,
            title=title,
            status=status,
            uploader=uploader,
            tags=tags,
            source_type=source_type,
            content=content,
        )
        self.db.add(document)
        await self.db.flush()
        return document

    async def create_chunk(self, *, doc_id: str, chunk_index: int, content: str) -> KnowledgeChunk:
        chunk = KnowledgeChunk(doc_id=doc_id, chunk_index=chunk_index, content=content)
        self.db.add(chunk)
        await self.db.flush()
        return chunk
