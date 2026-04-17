from fastapi import Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_current_user, get_dashboard_service
from src.models.auth import UserProfileSchema
from src.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary")
@handle_errors
async def get_dashboard_summary(
    current_user: UserProfileSchema = Depends(get_current_user),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    data = await dashboard_service.get_summary()
    return success_response(
        data=data.model_dump(),
        message="获取数据看板汇总成功",
        current_user=current_user.id,
    )


@router.get("/trends")
@handle_errors
async def get_dashboard_trends(
    current_user: UserProfileSchema = Depends(get_current_user),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    data = await dashboard_service.get_trends()
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取数据看板趋势成功",
        current_user=current_user.id,
    )


@router.get("/categories")
@handle_errors
async def get_dashboard_categories(
    current_user: UserProfileSchema = Depends(get_current_user),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    data = await dashboard_service.get_categories()
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取数据看板分类成功",
        current_user=current_user.id,
    )


@router.get("/low-confidence")
@handle_errors
async def get_dashboard_low_confidence(
    current_user: UserProfileSchema = Depends(get_current_user),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    data = await dashboard_service.get_low_confidence_items()
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取低置信度问题成功",
        current_user=current_user.id,
    )
