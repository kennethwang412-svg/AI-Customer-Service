from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ChatSessionSummarySchema(BaseModel):
    id: str
    title: str
    updated_at: datetime
    message_count: int


class ChatMessageSchema(BaseModel):
    id: int
    sender: str
    content: str
    meta: str | None
    created_at: datetime


class UserMemoryProfileSchema(BaseModel):
    name: str
    department: str
    city: str
    job_title: str
    hire_date: str
    common_needs: list[str]
    historical_preferences: list[str]


class ShortTermMemoryItemSchema(BaseModel):
    role: str
    content: str


class ChatSessionDetailSchema(BaseModel):
    id: str
    title: str
    updated_at: datetime
    messages: list[ChatMessageSchema]
    profile_memory: UserMemoryProfileSchema
    short_term_memory: list[ShortTermMemoryItemSchema]


class IntentRecognitionSchema(BaseModel):
    intent_level1: str
    intent_level2: str
    is_ambiguous: bool
    clarification_question: str | None = None


class SourceReferenceSchema(BaseModel):
    source_type: str
    title: str
    snippet: str
    score: float


class ChatMessageRequest(BaseModel):
    session_id: str = Field(..., description="当前会话 ID")
    message: str = Field(..., min_length=1, description="用户输入问题")
    clarification_round: int = Field(default=0, description="当前澄清轮次")


class ChatMessageResponseSchema(BaseModel):
    session_id: str
    user_message: ChatMessageSchema
    assistant_message: ChatMessageSchema
    intent: IntentRecognitionSchema
    sources: list[SourceReferenceSchema]
    confidence: float
    strategy: str
    requires_clarification: bool
    clarification_round: int
    rewritten_query: str


ChatMessageRequest.model_rebuild()
ChatMessageResponseSchema.model_rebuild()
