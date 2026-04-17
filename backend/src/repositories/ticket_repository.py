from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import ChatMessage, ChatSession, Ticket, TicketMessage


class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_tickets(self) -> list[Ticket]:
        result = await self.db.execute(
            select(Ticket)
            .options(
                selectinload(Ticket.assigned_agent),
                selectinload(Ticket.creator),
                selectinload(Ticket.messages),
            )
            .order_by(Ticket.updated_at.desc())
        )
        return list(result.scalars().all())

    async def get_ticket(self, ticket_id: str) -> Ticket | None:
        result = await self.db.execute(
            select(Ticket)
            .where(Ticket.id == ticket_id)
            .options(
                selectinload(Ticket.assigned_agent),
                selectinload(Ticket.creator),
                selectinload(Ticket.messages),
                selectinload(Ticket.session).selectinload(ChatSession.messages),
            )
        )
        return result.scalar_one_or_none()

    async def get_latest_ticket_by_session(self, session_id: str) -> Ticket | None:
        result = await self.db.execute(
            select(Ticket)
            .where(Ticket.session_id == session_id)
            .options(selectinload(Ticket.assigned_agent))
            .order_by(Ticket.created_at.desc())
        )
        return result.scalars().first()

    async def create_ticket(
        self,
        *,
        ticket_id: str,
        session_id: str,
        user_id: str,
        title: str,
        category: str,
        priority: str,
        status: str,
        intent_level1: str,
        intent_level2: str,
        summary: str,
    ) -> Ticket:
        ticket = Ticket(
            id=ticket_id,
            session_id=session_id,
            user_id=user_id,
            title=title,
            category=category,
            priority=priority,
            status=status,
            intent_level1=intent_level1,
            intent_level2=intent_level2,
            summary=summary,
        )
        self.db.add(ticket)
        await self.db.flush()
        return ticket

    async def create_ticket_message(
        self,
        *,
        ticket_id: str,
        sender: str,
        content: str,
        message_type: str = "reply",
    ) -> TicketMessage:
        message = TicketMessage(
            ticket_id=ticket_id,
            sender=sender,
            content=content,
            message_type=message_type,
        )
        self.db.add(message)
        await self.db.flush()
        return message

    async def create_chat_message(
        self,
        *,
        session_id: str,
        sender: str,
        content: str,
        meta: str | None = None,
    ) -> ChatMessage:
        message = ChatMessage(
            session_id=session_id,
            sender=sender,
            content=content,
            meta=meta,
        )
        self.db.add(message)
        session = await self.db.get(ChatSession, session_id)
        if session is not None:
            session.updated_at = datetime.utcnow()
        await self.db.flush()
        return message

    async def touch_ticket(self, ticket: Ticket) -> None:
        ticket.updated_at = datetime.utcnow()
        await self.db.flush()

    async def update_ticket_status(self, ticket: Ticket, status: str) -> None:
        ticket.status = status
        ticket.updated_at = datetime.utcnow()
        if status == "已解决":
            ticket.resolved_at = datetime.utcnow()
        await self.db.flush()

    async def assign_agent(self, ticket: Ticket, agent_id: str) -> None:
        ticket.assigned_agent_id = agent_id
        ticket.updated_at = datetime.utcnow()
        await self.db.flush()
