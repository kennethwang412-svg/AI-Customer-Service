from __future__ import annotations

from pydantic import BaseModel, Field


class NavItemSchema(BaseModel):
    label: str
    route: str


class LoginRequest(BaseModel):
    account: str = Field(..., description="登录账号")
    password: str = Field(..., description="登录密码")
    user_id: str | None = Field(default=None, description="前端模拟角色选择")


class UserProfileSchema(BaseModel):
    id: str
    name: str
    role: str
    role_label: str
    department: str
    nav_items: list[NavItemSchema]
    home_route: str


class LoginResponse(BaseModel):
    token: str
    user: UserProfileSchema
