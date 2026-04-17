from fastapi import Body, Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_current_user, get_review_service
from src.models.auth import UserProfileSchema
from src.models.review import ReviewSubmitRequest
from src.services.review_service import ReviewService

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.get("/tickets")
@handle_errors
async def list_review_tickets(
    current_user: UserProfileSchema = Depends(get_current_user),
    review_service: ReviewService = Depends(get_review_service),
):
    data = await review_service.list_review_tickets()
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取质检工单列表成功",
        current_user=current_user.id,
    )


@router.get("/tickets/{ticket_id}")
@handle_errors
async def get_review_ticket_detail(
    ticket_id: str,
    current_user: UserProfileSchema = Depends(get_current_user),
    review_service: ReviewService = Depends(get_review_service),
):
    data = await review_service.get_review_detail(ticket_id)
    return success_response(
        data=data.model_dump(),
        message="获取质检详情成功",
        current_user=current_user.id,
    )


@router.post("/tickets/{ticket_id}")
@handle_errors
async def submit_review_ticket(
    ticket_id: str,
    payload: ReviewSubmitRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    review_service: ReviewService = Depends(get_review_service),
):
    data = await review_service.submit_review(ticket_id, payload, current_user)
    return success_response(
        data=data.model_dump(),
        message="提交质检结果成功",
        current_user=current_user.id,
    )
