from __future__ import annotations

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import get_db
from src.models.auth import UserProfileSchema
from src.repositories.chat_repository import ChatRepository
from src.repositories.dashboard_repository import DashboardRepository
from src.repositories.knowledge_repository import KnowledgeRepository
from src.repositories.retrieval_repository import RetrievalRepository
from src.repositories.review_repository import ReviewRepository
from src.repositories.ticket_repository import TicketRepository
from src.repositories.user_repository import UserRepository
from src.services.auth_service import AuthService
from src.services.chat_service import ChatService
from src.services.dashboard_service import DashboardService
from src.services.knowledge_service import KnowledgeService
from src.services.review_service import ReviewService
from src.services.ticket_service import TicketService


def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_auth_service(repo: UserRepository = Depends(get_user_repository)) -> AuthService:
    return AuthService(repo)


def get_chat_repository(db: AsyncSession = Depends(get_db)) -> ChatRepository:
    return ChatRepository(db)


def get_retrieval_repository(db: AsyncSession = Depends(get_db)) -> RetrievalRepository:
    return RetrievalRepository(db)


def get_ticket_repository(db: AsyncSession = Depends(get_db)) -> TicketRepository:
    return TicketRepository(db)


def get_review_repository(db: AsyncSession = Depends(get_db)) -> ReviewRepository:
    return ReviewRepository(db)


def get_dashboard_repository(db: AsyncSession = Depends(get_db)) -> DashboardRepository:
    return DashboardRepository(db)


def get_chat_service(
    repo: ChatRepository = Depends(get_chat_repository),
    retrieval_repo: RetrievalRepository = Depends(get_retrieval_repository),
) -> ChatService:
    return ChatService(repo, retrieval_repo)


def get_ticket_service(
    repo: TicketRepository = Depends(get_ticket_repository),
    retrieval_repo: RetrievalRepository = Depends(get_retrieval_repository),
) -> TicketService:
    return TicketService(repo, retrieval_repo)


def get_review_service(repo: ReviewRepository = Depends(get_review_repository)) -> ReviewService:
    return ReviewService(repo)


def get_dashboard_service(
    repo: DashboardRepository = Depends(get_dashboard_repository),
) -> DashboardService:
    return DashboardService(repo)


def get_knowledge_repository(db: AsyncSession = Depends(get_db)) -> KnowledgeRepository:
    return KnowledgeRepository(db)


def get_knowledge_service(
    repo: KnowledgeRepository = Depends(get_knowledge_repository),
) -> KnowledgeService:
    return KnowledgeService(repo)


async def get_current_user(
    authorization: str | None = Header(default=None),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserProfileSchema:
    if not authorization or not authorization.startswith("Bearer "):
        raise ValueError("缺少登录凭证")

    token = authorization.replace("Bearer ", "", 1).strip()
    if not token.startswith("mock-token-"):
        raise ValueError("登录凭证无效")

    user_id = token.replace("mock-token-", "", 1)
    return await auth_service.get_current_user(user_id)
