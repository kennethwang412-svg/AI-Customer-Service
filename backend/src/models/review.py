from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from src.models.ticket import TicketMessageSchema, TicketTimelineStepSchema


class ReviewTicketSummarySchema(BaseModel):
    id: str
    title: str
    category: str
    priority: str
    status: str
    resolved_at: datetime | None = None
    updated_at: datetime
    assigned_agent_name: str | None = None
    review_status: str
    ai_score: int
    final_score: int | None = None


class ReviewSuggestionSchema(BaseModel):
    score: int
    comment: str
    strengths: list[str]
    risks: list[str]


class ReviewDetailSchema(BaseModel):
    id: str
    session_id: str
    title: str
    category: str
    priority: str
    status: str
    resolved_at: datetime | None = None
    updated_at: datetime
    user_name: str
    assigned_agent_name: str | None = None
    summary: str
    timeline: list[TicketTimelineStepSchema]
    messages: list[TicketMessageSchema]
    ai_review: ReviewSuggestionSchema
    final_score: int | None = None
    final_comment: str = ""
    reviewer_name: str | None = None
    reviewed_at: datetime | None = None


class ReviewSubmitRequest(BaseModel):
    final_score: int = Field(..., ge=0, le=100)
    final_comment: str = Field(..., min_length=1, description="人工最终评价")
