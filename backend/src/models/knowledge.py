from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class KnowledgeUploadRequest(BaseModel):
    title: str = Field(..., description="Markdown 文档名称")
    content: str = Field(..., description="Markdown 文档内容")
    uploader: str = Field(..., description="上传人")
    tags: list[str] = Field(default_factory=list, description="标签")


class KnowledgeChunkSchema(BaseModel):
    id: int
    chunk_index: int
    content: str


class KnowledgeDocumentSchema(BaseModel):
    id: str
    title: str
    status: str
    uploader: str
    uploaded_at: datetime
    tags: list[str]
    chunk_count: int


class KnowledgeDocumentDetailSchema(KnowledgeDocumentSchema):
    source_type: str
    content: str
    chunks: list[KnowledgeChunkSchema]


class KnowledgeStatsSchema(BaseModel):
    total: int
    processing: int
    completed: int
    failed: int


class KnowledgeListResponse(BaseModel):
    stats: KnowledgeStatsSchema
    documents: list[KnowledgeDocumentSchema]
