from __future__ import annotations

from datetime import datetime

from src.models.auth import UserProfileSchema
from src.models.ticket import (
    ChatTransferRequest,
    TicketDetailSchema,
    TicketKnowledgeSchema,
    TicketReplyRequest,
    TicketStatusRequest,
    TicketSummarySchema,
    TicketTimelineStepSchema,
    TicketTransferResponseSchema,
)
from src.repositories.retrieval_repository import RetrievalRepository
from src.repositories.ticket_repository import TicketRepository


class TicketService:
    def __init__(self, repo: TicketRepository, retrieval_repo: RetrievalRepository):
        self.repo = repo
        self.retrieval_repo = retrieval_repo

    async def transfer_from_chat(
        self,
        current_user: UserProfileSchema,
        payload: ChatTransferRequest,
    ) -> TicketTransferResponseSchema:
        existing = await self.repo.get_latest_ticket_by_session(payload.session_id)
        if existing and existing.status != "已解决":
            return TicketTransferResponseSchema(
                ticket_id=existing.id,
                status=existing.status,
                title=existing.title,
            )

        title = payload.latest_question[:30]
        priority = self._decide_priority(payload.intent_level1, payload.intent_level2, payload.latest_question)
        ticket_id = self._generate_ticket_id()
        summary = payload.summary or self._build_summary(payload)
        ticket = await self.repo.create_ticket(
            ticket_id=ticket_id,
            session_id=payload.session_id,
            user_id=current_user.id,
            title=title,
            category=payload.category,
            priority=priority,
            status="待受理",
            intent_level1=payload.intent_level1,
            intent_level2=payload.intent_level2,
            summary=summary,
        )
        await self.repo.create_ticket_message(
            ticket_id=ticket.id,
            sender="system",
            message_type="event",
            content="员工发起转人工，系统已自动同步当前会话摘要。",
        )
        await self.repo.create_chat_message(
            session_id=ticket.session_id,
            sender="system",
            content=f"已转人工，系统已创建工单 {ticket.id}，当前状态为「待受理」。",
            meta=f"工单创建：{ticket.id}",
        )
        if payload.latest_answer:
            await self.repo.create_ticket_message(
                ticket_id=ticket.id,
                sender="system",
                message_type="event",
                content=f"AI 最新建议：{payload.latest_answer}",
            )
        if payload.source_titles:
            await self.repo.create_ticket_message(
                ticket_id=ticket.id,
                sender="system",
                message_type="event",
                content=f"命中来源：{'、'.join(payload.source_titles[:3])}",
            )

        return TicketTransferResponseSchema(
            ticket_id=ticket.id,
            status=ticket.status,
            title=ticket.title,
        )

    async def list_tickets(self) -> list[TicketSummarySchema]:
        tickets = await self.repo.list_tickets()
        return [
            TicketSummarySchema(
                id=ticket.id,
                session_id=ticket.session_id,
                title=ticket.title,
                priority=ticket.priority,
                status=ticket.status,
                updated_at=ticket.updated_at,
                category=ticket.category,
                assigned_agent_name=ticket.assigned_agent.name if ticket.assigned_agent else None,
            )
            for ticket in tickets
        ]

    async def get_ticket_detail(self, ticket_id: str) -> TicketDetailSchema:
        ticket = await self.repo.get_ticket(ticket_id)
        if ticket is None:
            raise FileNotFoundError("工单不存在")

        knowledge = await self.retrieval_repo.search_knowledge_candidates(
            f"{ticket.title} {ticket.summary} {ticket.intent_level1} {ticket.intent_level2}"
        )

        return TicketDetailSchema(
            id=ticket.id,
            session_id=ticket.session_id,
            user_name=ticket.creator.name,
            title=ticket.title,
            category=ticket.category,
            priority=ticket.priority,
            status=ticket.status,
            intent_level1=ticket.intent_level1,
            intent_level2=ticket.intent_level2,
            summary=ticket.summary,
            assigned_agent_name=ticket.assigned_agent.name if ticket.assigned_agent else None,
            updated_at=ticket.updated_at,
            messages=[
                {
                    "id": message.id,
                    "sender": message.sender,
                    "message_type": message.message_type,
                    "content": message.content,
                    "created_at": message.created_at,
                }
                for message in sorted(ticket.messages, key=lambda item: item.created_at)
            ],
            timeline=self._build_timeline(ticket),
            smart_reply=self._build_smart_reply(ticket),
            recommended_knowledge=[
                TicketKnowledgeSchema(
                    title=item["title"],
                    source_type=item["source_type"],
                    snippet=item["snippet"],
                    score=item["score"],
                )
                for item in knowledge
            ],
        )

    async def accept_ticket(self, ticket_id: str, current_user: UserProfileSchema) -> TicketDetailSchema:
        ticket = await self.repo.get_ticket(ticket_id)
        if ticket is None:
            raise FileNotFoundError("工单不存在")

        await self.repo.assign_agent(ticket, current_user.id)
        await self.repo.update_ticket_status(ticket, "处理中")
        await self.repo.create_ticket_message(
            ticket_id=ticket.id,
            sender="agent",
            message_type="event",
            content=f"{current_user.name} 已接单，状态更新为处理中。",
        )
        await self.repo.create_chat_message(
            session_id=ticket.session_id,
            sender="system",
            content=f"坐席 {current_user.name} 已接单，工单状态更新为「处理中」。",
            meta=f"工单状态：{ticket.id}",
        )
        return await self.get_ticket_detail(ticket.id)

    async def update_status(
        self,
        ticket_id: str,
        payload: TicketStatusRequest,
        current_user: UserProfileSchema,
    ) -> TicketDetailSchema:
        ticket = await self.repo.get_ticket(ticket_id)
        if ticket is None:
            raise FileNotFoundError("工单不存在")

        await self.repo.update_ticket_status(ticket, payload.status)
        await self.repo.create_ticket_message(
            ticket_id=ticket.id,
            sender="system",
            message_type="event",
            content=f"{current_user.name} 将工单状态更新为「{payload.status}」。",
        )
        await self.repo.create_chat_message(
            session_id=ticket.session_id,
            sender="system",
            content=f"工单 {ticket.id} 状态已更新为「{payload.status}」。",
            meta=f"工单状态：{ticket.id}",
        )
        return await self.get_ticket_detail(ticket.id)

    async def reply_ticket(
        self,
        ticket_id: str,
        payload: TicketReplyRequest,
        current_user: UserProfileSchema,
    ) -> TicketDetailSchema:
        ticket = await self.repo.get_ticket(ticket_id)
        if ticket is None:
            raise FileNotFoundError("工单不存在")

        cleaned = payload.message.strip()
        if not cleaned:
            raise ValueError("回复内容不能为空")

        await self.repo.create_ticket_message(
            ticket_id=ticket.id,
            sender="agent",
            message_type="reply",
            content=cleaned,
        )
        await self.repo.create_chat_message(
            session_id=ticket.session_id,
            sender="agent",
            content=cleaned,
            meta=f"工单同步：{ticket.id}",
        )
        await self.repo.touch_ticket(ticket)
        return await self.get_ticket_detail(ticket.id)

    def _build_summary(self, payload: ChatTransferRequest) -> str:
        parts = [f"用户问题：{payload.latest_question}"]
        if payload.latest_answer:
            parts.append(f"AI 已回复：{payload.latest_answer}")
        if payload.source_titles:
            parts.append(f"命中来源：{'、'.join(payload.source_titles[:3])}")
        return "；".join(parts)

    def _build_smart_reply(self, ticket) -> str:
        latest_question = ""
        if ticket.session and ticket.session.messages:
            user_messages = [item.content for item in ticket.session.messages if item.sender == "user"]
            latest_question = user_messages[-1] if user_messages else ""

        if latest_question:
            return (
                f"建议先根据员工反馈的「{latest_question}」，按以下步骤排查："
                "1.确认问题现象 2.核验账号/设备状态 3.检查最近变更记录 4.按知识库标准流程执行。"
            )
        return "建议先与员工确认：1.具体问题现象 2.发生时间 3.报错信息 4.已尝试的操作，然后按知识库标准步骤排查。"

    def _build_timeline(self, ticket) -> list[TicketTimelineStepSchema]:
        steps: list[TicketTimelineStepSchema] = []
        for index, message in enumerate(sorted(ticket.messages, key=lambda item: item.created_at), start=1):
            tone = "default"
            if "处理中" in message.content or "已接单" in message.content or message.sender == "agent":
                tone = "success"
            if "待用户反馈" in message.content:
                tone = "warning"
            steps.append(
                TicketTimelineStepSchema(
                    id=f"step-{index}",
                    title=self._timeline_title(message),
                    time=message.created_at.strftime("%m-%d %H:%M"),
                    description=message.content,
                    tone=tone,
                )
            )
        return steps

    def _timeline_title(self, message) -> str:
        if message.message_type == "reply":
            return "坐席回复"
        if "接单" in message.content:
            return "坐席接单"
        if "状态更新" in message.content or "状态" in message.content:
            return "状态流转"
        return "系统记录"

    def _decide_priority(self, intent_level1: str, intent_level2: str, latest_question: str) -> str:
        normalized = latest_question.lower()
        if "vpn" in normalized or "远程" in normalized or intent_level2 == "网络权限":
            return "高"
        if intent_level1 == "权限问题":
            return "高"
        return "中"

    def _generate_ticket_id(self) -> str:
        return f"TK-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
