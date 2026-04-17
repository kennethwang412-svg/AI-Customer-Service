from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import ChatSession, KnowledgeDocument, QualityReview, Ticket


class DashboardRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_sessions(self) -> list[ChatSession]:
        result = await self.db.execute(
            select(ChatSession)
            .options(
                selectinload(ChatSession.messages),
                selectinload(ChatSession.tickets),
            )
            .order_by(ChatSession.updated_at.asc())
        )
        return list(result.scalars().all())

    async def list_documents(self) -> list[KnowledgeDocument]:
        result = await self.db.execute(
            select(KnowledgeDocument).order_by(KnowledgeDocument.uploaded_at.asc())
        )
        return list(result.scalars().all())

    async def list_tickets(self) -> list[Ticket]:
        result = await self.db.execute(
            select(Ticket)
            .options(
                selectinload(Ticket.messages),
                selectinload(Ticket.quality_review).selectinload(QualityReview.reviewer),
                selectinload(Ticket.session).selectinload(ChatSession.messages),
            )
            .order_by(Ticket.created_at.asc())
        )
        return list(result.scalars().all())
