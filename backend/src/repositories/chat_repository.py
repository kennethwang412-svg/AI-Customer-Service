from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import ChatMessage, ChatSession, UserProfileMemory


class ChatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_sessions(self, user_id: str) -> list[ChatSession]:
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.user_id == user_id)
            .options(selectinload(ChatSession.messages))
            .order_by(ChatSession.updated_at.desc())
        )
        return list(result.scalars().all())

    async def get_session(self, user_id: str, session_id: str) -> ChatSession | None:
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.user_id == user_id, ChatSession.id == session_id)
            .options(selectinload(ChatSession.messages), selectinload(ChatSession.user))
        )
        return result.scalar_one_or_none()

    async def get_profile_memory(self, user_id: str) -> UserProfileMemory | None:
        result = await self.db.execute(
            select(UserProfileMemory).where(UserProfileMemory.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_session(self, *, user_id: str, title: str = "新会话") -> ChatSession:
        session = ChatSession(
            id=f"cs-{uuid4().hex[:8]}",
            user_id=user_id,
            title=title,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def create_message(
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
        await self.db.flush()
        return message

    async def touch_session(self, session: ChatSession, *, title: str | None = None) -> None:
        session.updated_at = datetime.utcnow()
        if title:
            session.title = title
        await self.db.flush()

    async def flush(self) -> None:
        await self.db.flush()
