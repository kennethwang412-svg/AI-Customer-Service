from __future__ import annotations

from src.db.models import User
from src.models.auth import LoginRequest, LoginResponse, NavItemSchema, UserProfileSchema
from src.repositories.user_repository import UserRepository

ROLE_NAV_ITEMS: dict[str, list[NavItemSchema]] = {
    "employee": [NavItemSchema(label="员工端", route="/employee")],
    "agent": [NavItemSchema(label="坐席端", route="/agent")],
    "quality": [NavItemSchema(label="质检端", route="/quality")],
    "admin": [
        NavItemSchema(label="员工端", route="/employee"),
        NavItemSchema(label="坐席端", route="/agent"),
        NavItemSchema(label="质检端", route="/quality"),
        NavItemSchema(label="知识库", route="/knowledge"),
        NavItemSchema(label="数据看板", route="/dashboard"),
    ],
}


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def login(self, payload: LoginRequest) -> LoginResponse:
        user = None
        if payload.user_id:
            user = await self.repo.get_by_id(payload.user_id)
        if user is None:
            user = await self.repo.get_by_account(payload.account)

        if user is None or user.password != payload.password:
            raise ValueError("账号或密码错误")

        return LoginResponse(
            token=f"mock-token-{user.id}",
            user=self._build_user_profile(user),
        )

    async def get_current_user(self, user_id: str) -> UserProfileSchema:
        user = await self.repo.get_by_id(user_id)
        if user is None:
            raise ValueError("用户不存在")
        return self._build_user_profile(user)

    def _build_user_profile(self, user: User) -> UserProfileSchema:
        return UserProfileSchema(
            id=user.id,
            name=user.name,
            role=user.role,
            role_label=user.role_label,
            department=user.department,
            nav_items=ROLE_NAV_ITEMS[user.role],
            home_route=user.home_route,
        )
