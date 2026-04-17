from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import ChatSession, QualityReview, Ticket


class ReviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_resolved_tickets(self) -> list[Ticket]:
        result = await self.db.execute(
            select(Ticket)
            .where((Ticket.status == "已解决") | (Ticket.resolved_at.is_not(None)))
            .options(
                selectinload(Ticket.assigned_agent),
                selectinload(Ticket.creator),
                selectinload(Ticket.messages),
                selectinload(Ticket.quality_review).selectinload(QualityReview.reviewer),
            )
            .order_by(Ticket.updated_at.desc())
        )
        return list(result.scalars().all())

    async def get_ticket_for_review(self, ticket_id: str) -> Ticket | None:
        result = await self.db.execute(
            select(Ticket)
            .where(Ticket.id == ticket_id)
            .options(
                selectinload(Ticket.assigned_agent),
                selectinload(Ticket.creator),
                selectinload(Ticket.messages),
                selectinload(Ticket.session).selectinload(ChatSession.messages),
                selectinload(Ticket.quality_review).selectinload(QualityReview.reviewer),
            )
        )
        return result.scalar_one_or_none()

    async def save_review(
        self,
        *,
        ticket: Ticket,
        reviewer_id: str,
        ai_score: int,
        ai_comment: str,
        ai_strengths: list[str],
        ai_risks: list[str],
        final_score: int,
        final_comment: str,
    ) -> QualityReview:
        review = ticket.quality_review
        if review is None:
            review = QualityReview(ticket_id=ticket.id)
            self.db.add(review)
            ticket.quality_review = review

        review.reviewer_id = reviewer_id
        review.ai_score = ai_score
        review.ai_comment = ai_comment
        review.ai_strengths = "||".join(ai_strengths)
        review.ai_risks = "||".join(ai_risks)
        review.final_score = final_score
        review.final_comment = final_comment
        review.reviewed_at = datetime.utcnow()
        review.updated_at = datetime.utcnow()
        await self.db.flush()
        return review
