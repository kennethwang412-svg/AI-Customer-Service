from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TicketSummarySchema(BaseModel):
    id: str
    session_id: str
    title: str
    priority: str
    status: str
    updated_at: datetime
    category: str
    assigned_agent_name: str | None = None


class TicketMessageSchema(BaseModel):
    id: int
    sender: str
    message_type: str
    content: str
    created_at: datetime


class TicketTimelineStepSchema(BaseModel):
    id: str
    title: str
    time: str
    description: str
    tone: str = "default"


class TicketKnowledgeSchema(BaseModel):
    title: str
    source_type: str
    snippet: str
    score: float


class TicketDetailSchema(BaseModel):
    id: str
    session_id: str
    user_name: str
    title: str
    category: str
    priority: str
    status: str
    intent_level1: str
    intent_level2: str
    summary: str
    assigned_agent_name: str | None = None
    updated_at: datetime
    messages: list[TicketMessageSchema]
    timeline: list[TicketTimelineStepSchema]
    smart_reply: str
    recommended_knowledge: list[TicketKnowledgeSchema]


class ChatTransferRequest(BaseModel):
    session_id: str = Field(..., description="员工当前会话 ID")
    latest_question: str = Field(..., description="最近一次用户提问")
    latest_answer: str | None = Field(default=None, description="最近一次 AI 回答")
    intent_level1: str = Field(default="通用咨询")
    intent_level2: str = Field(default="待澄清")
    category: str = Field(default="咨询类")
    summary: str = Field(default="", description="转人工摘要")
    source_titles: list[str] = Field(default_factory=list, description="命中来源标题")


class TicketReplyRequest(BaseModel):
    message: str = Field(..., min_length=1, description="坐席回复内容")


class TicketStatusRequest(BaseModel):
    status: str = Field(..., description="工单状态")


class TicketTransferResponseSchema(BaseModel):
    ticket_id: str
    status: str
    title: str
