from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from src.models.knowledge import (
    KnowledgeChunkSchema,
    KnowledgeDocumentDetailSchema,
    KnowledgeDocumentSchema,
    KnowledgeListResponse,
    KnowledgeStatsSchema,
    KnowledgeUploadRequest,
)
from src.repositories.knowledge_repository import KnowledgeRepository


class KnowledgeService:
    def __init__(self, repo: KnowledgeRepository):
        self.repo = repo

    async def list_documents(self) -> KnowledgeListResponse:
        documents = await self.repo.list_documents()
        stats = KnowledgeStatsSchema(
            total=await self.repo.count_all(),
            processing=await self.repo.count_by_status("处理中"),
            completed=await self.repo.count_by_status("已完成"),
            failed=await self.repo.count_by_status("失败"),
        )

        return KnowledgeListResponse(
            stats=stats,
            documents=[self._to_document_schema(document) for document in documents],
        )

    async def get_document_detail(self, document_id: str) -> KnowledgeDocumentDetailSchema:
        document = await self.repo.get_document(document_id)
        if document is None:
            raise FileNotFoundError("知识文档不存在")
        return self._to_document_detail_schema(document)

    async def upload_document(self, payload: KnowledgeUploadRequest) -> KnowledgeDocumentDetailSchema:
        if not payload.title.endswith(".md"):
            raise ValueError("当前仅支持上传 .md 文件")

        cleaned_content = payload.content.strip()
        if not cleaned_content:
            raise ValueError("文档内容不能为空")

        status = "已完成"
        if "失败" in payload.title:
            status = "失败"
        elif "处理中" in payload.title:
            status = "处理中"

        document_id = f"doc-{uuid4().hex[:8]}"
        document = await self.repo.create_document(
            document_id=document_id,
            title=payload.title,
            content=cleaned_content,
            uploader=payload.uploader,
            tags=",".join(payload.tags),
            status=status,
        )

        chunks: list[str] = []
        if status != "失败":
            chunks = self._split_into_chunks(cleaned_content)
            for index, chunk in enumerate(chunks, start=1):
                await self.repo.create_chunk(doc_id=document.id, chunk_index=index, content=chunk)

        detail = await self.repo.get_document(document.id)
        if detail is None:
            raise FileNotFoundError("上传后的知识文档不存在")
        return self._to_document_detail_schema(detail)

    def _split_into_chunks(self, content: str) -> list[str]:
        raw_chunks = [item.strip() for item in content.split("\n\n") if item.strip()]
        if raw_chunks:
            return raw_chunks
        return [content]

    def _to_document_schema(self, document) -> KnowledgeDocumentSchema:
        tags = [tag for tag in document.tags.split(",") if tag]
        return KnowledgeDocumentSchema(
            id=document.id,
            title=document.title,
            status=document.status,
            uploader=document.uploader,
            uploaded_at=document.uploaded_at,
            tags=tags,
            chunk_count=len(document.chunks),
        )

    def _to_document_detail_schema(self, document) -> KnowledgeDocumentDetailSchema:
        base = self._to_document_schema(document)
        return KnowledgeDocumentDetailSchema(
            **base.model_dump(),
            source_type=document.source_type,
            content=document.content,
            chunks=[
                KnowledgeChunkSchema(
                    id=chunk.id,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                )
                for chunk in sorted(document.chunks, key=lambda item: item.chunk_index)
            ],
        )
