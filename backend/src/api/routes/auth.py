from fastapi import Body, Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_auth_service, get_current_user
from src.models.auth import LoginRequest, UserProfileSchema
from src.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
@handle_errors
async def login(
    payload: LoginRequest = Body(...),
    auth_service: AuthService = Depends(get_auth_service),
):
    data = await auth_service.login(payload)
    return success_response(data=data.model_dump(), message="登录成功")


@router.get("/me")
@handle_errors
async def me(current_user: UserProfileSchema = Depends(get_current_user)):
    return success_response(data=current_user.model_dump(), message="获取当前用户成功")
