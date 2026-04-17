from fastapi import Body, Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_current_user, get_ticket_service
from src.models.auth import UserProfileSchema
from src.models.ticket import TicketReplyRequest, TicketStatusRequest
from src.services.ticket_service import TicketService

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.get("")
@handle_errors
async def list_tickets(
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.list_tickets()
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取工单列表成功",
        current_user=current_user.id,
    )


@router.get("/{ticket_id}")
@handle_errors
async def get_ticket_detail(
    ticket_id: str,
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.get_ticket_detail(ticket_id)
    return success_response(
        data=data.model_dump(),
        message="获取工单详情成功",
        current_user=current_user.id,
    )


@router.post("/{ticket_id}/accept")
@handle_errors
async def accept_ticket(
    ticket_id: str,
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.accept_ticket(ticket_id, current_user)
    return success_response(
        data=data.model_dump(),
        message="工单接单成功",
        current_user=current_user.id,
    )


@router.post("/{ticket_id}/status")
@handle_errors
async def update_ticket_status(
    ticket_id: str,
    payload: TicketStatusRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.update_status(ticket_id, payload, current_user)
    return success_response(
        data=data.model_dump(),
        message="工单状态更新成功",
        current_user=current_user.id,
    )


@router.post("/{ticket_id}/reply")
@handle_errors
async def reply_ticket(
    ticket_id: str,
    payload: TicketReplyRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.reply_ticket(ticket_id, payload, current_user)
    return success_response(
        data=data.model_dump(),
        message="工单回复成功",
        current_user=current_user.id,
    )
