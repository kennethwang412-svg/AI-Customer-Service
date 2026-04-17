from fastapi import Body, Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_chat_service, get_current_user, get_ticket_service
from src.models.auth import UserProfileSchema
from src.models.chat import ChatMessageRequest
from src.models.ticket import ChatTransferRequest
from src.services.chat_service import ChatService
from src.services.ticket_service import TicketService

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions")
@handle_errors
async def create_session(
    current_user: UserProfileSchema = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    data = await chat_service.create_session(current_user)
    return success_response(
        data=data.model_dump(),
        message="创建会话成功",
        current_user=current_user.id,
    )


@router.get("/sessions")
@handle_errors
async def list_sessions(
    current_user: UserProfileSchema = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    data = await chat_service.list_sessions(current_user)
    return success_response(
        data=[item.model_dump() for item in data],
        message="获取会话列表成功",
        current_user=current_user.id,
    )


@router.get("/sessions/{session_id}")
@handle_errors
async def get_session_detail(
    session_id: str,
    current_user: UserProfileSchema = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    data = await chat_service.get_session_detail(current_user, session_id)
    return success_response(
        data=data.model_dump(),
        message="获取会话详情成功",
        current_user=current_user.id,
    )


@router.post("/message")
@handle_errors
async def send_message(
    payload: ChatMessageRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    data = await chat_service.send_message(current_user, payload)
    return success_response(
        data=data.model_dump(),
        message="发送消息成功",
        current_user=current_user.id,
    )


@router.post("/transfer")
@handle_errors
async def transfer_to_agent(
    payload: ChatTransferRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
):
    data = await ticket_service.transfer_from_chat(current_user, payload)
    return success_response(
        data=data.model_dump(),
        message="转人工建单成功",
        current_user=current_user.id,
    )
