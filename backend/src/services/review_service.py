from __future__ import annotations

from datetime import datetime

from src.models.auth import UserProfileSchema
from src.models.review import (
    ReviewDetailSchema,
    ReviewSubmitRequest,
    ReviewSuggestionSchema,
    ReviewTicketSummarySchema,
)
from src.models.ticket import TicketMessageSchema, TicketTimelineStepSchema
from src.repositories.review_repository import ReviewRepository


class ReviewService:
    def __init__(self, repo: ReviewRepository):
        self.repo = repo

    async def list_review_tickets(self) -> list[ReviewTicketSummarySchema]:
        tickets = await self.repo.list_resolved_tickets()
        results: list[ReviewTicketSummarySchema] = []
        for ticket in tickets:
            ai_review = self._build_ai_review(ticket)
            results.append(
                ReviewTicketSummarySchema(
                    id=ticket.id,
                    title=ticket.title,
                    category=ticket.category,
                    priority=ticket.priority,
                    status=ticket.status,
                    resolved_at=ticket.resolved_at,
                    updated_at=ticket.updated_at,
                    assigned_agent_name=ticket.assigned_agent.name if ticket.assigned_agent else None,
                    review_status="已评分" if ticket.quality_review and ticket.quality_review.final_score is not None else "待评分",
                    ai_score=ticket.quality_review.ai_score if ticket.quality_review else ai_review.score,
                    final_score=ticket.quality_review.final_score if ticket.quality_review else None,
                )
            )
        return results

    async def get_review_detail(self, ticket_id: str) -> ReviewDetailSchema:
        ticket = await self.repo.get_ticket_for_review(ticket_id)
        if ticket is None:
            raise FileNotFoundError("质检工单不存在")

        if ticket.status != "已解决" and ticket.resolved_at is None:
            raise ValueError("仅支持已解决工单质检")

        ai_review = self._build_ai_review(ticket)
        review = ticket.quality_review
        return ReviewDetailSchema(
            id=ticket.id,
            session_id=ticket.session_id,
            title=ticket.title,
            category=ticket.category,
            priority=ticket.priority,
            status=ticket.status,
            resolved_at=ticket.resolved_at,
            updated_at=ticket.updated_at,
            user_name=ticket.creator.name,
            assigned_agent_name=ticket.assigned_agent.name if ticket.assigned_agent else None,
            summary=ticket.summary,
            timeline=self._build_timeline(ticket),
            messages=[
                TicketMessageSchema(
                    id=item.id,
                    sender=item.sender,
                    message_type=item.message_type,
                    content=item.content,
                    created_at=item.created_at,
                )
                for item in sorted(ticket.messages, key=lambda message: message.created_at)
            ],
            ai_review=ReviewSuggestionSchema(
                score=review.ai_score if review else ai_review.score,
                comment=review.ai_comment if review and review.ai_comment else ai_review.comment,
                strengths=review.ai_strengths.split("||") if review and review.ai_strengths else ai_review.strengths,
                risks=review.ai_risks.split("||") if review and review.ai_risks else ai_review.risks,
            ),
            final_score=review.final_score if review else None,
            final_comment=review.final_comment if review else "",
            reviewer_name=review.reviewer.name if review and review.reviewer else None,
            reviewed_at=review.reviewed_at if review else None,
        )

    async def submit_review(
        self,
        ticket_id: str,
        payload: ReviewSubmitRequest,
        current_user: UserProfileSchema,
    ) -> ReviewDetailSchema:
        ticket = await self.repo.get_ticket_for_review(ticket_id)
        if ticket is None:
            raise FileNotFoundError("质检工单不存在")
        if ticket.status != "已解决" and ticket.resolved_at is None:
            raise ValueError("仅支持已解决工单质检")

        ai_review = self._build_ai_review(ticket)
        await self.repo.save_review(
            ticket=ticket,
            reviewer_id=current_user.id,
            ai_score=ai_review.score,
            ai_comment=ai_review.comment,
            ai_strengths=ai_review.strengths,
            ai_risks=ai_review.risks,
            final_score=payload.final_score,
            final_comment=payload.final_comment.strip(),
        )
        return await self.get_review_detail(ticket_id)

    def _build_ai_review(self, ticket) -> ReviewSuggestionSchema:
        messages = sorted(ticket.messages, key=lambda item: item.created_at)
        agent_replies = [item for item in messages if item.sender == "agent" and item.message_type == "reply"]
        status_events = [item for item in messages if item.message_type == "event"]
        score = 76
        strengths: list[str] = []
        risks: list[str] = []

        if ticket.assigned_agent_id:
            score += 6
            strengths.append("工单已明确归属到具体坐席，责任链路清晰。")
        else:
            risks.append("工单缺少明确接单人，不利于责任归因。")

        if agent_replies:
            score += 8
            strengths.append("坐席提供了人工回复，具备主动跟进意识。")
        else:
            risks.append("全流程缺少坐席明确回复，员工感知可能不足。")

        if len(agent_replies) >= 2:
            score += 4
            strengths.append("存在多轮人工跟进，说明过程追踪较完整。")
        else:
            risks.append("人工跟进轮次偏少，建议增加结果确认或补充解释。")

        if any("待用户反馈" in item.content for item in status_events):
            score += 3
            strengths.append("流程中包含等待用户反馈节点，说明有结果确认意识。")
        else:
            risks.append("未体现等待用户确认节点，闭环感仍可加强。")

        handling_minutes = 0
        if ticket.resolved_at is not None:
            handling_minutes = max(0, int((ticket.resolved_at - ticket.created_at).total_seconds() // 60))
            if handling_minutes <= 120:
                score += 5
                strengths.append("整体处理时长较短，响应效率较好。")
            else:
                risks.append("处理时长偏长，建议优化排查与升级协同效率。")

        latest_reply_text = " ".join(item.content for item in agent_replies[-2:])
        if "请" in latest_reply_text or "建议" in latest_reply_text:
            score += 2
            strengths.append("回复包含明确动作指引，便于员工执行。")
        else:
            risks.append("回复的可执行步骤不够明确，建议补充操作指引。")

        score = min(96, max(68, score))

        comment_parts = []
        if strengths:
            comment_parts.append(f"本单优点：{strengths[0]}")
        if risks:
            comment_parts.append(f"待改进点：{risks[0]}")
        if handling_minutes:
            comment_parts.append(f"本次处理耗时约 {handling_minutes} 分钟。")

        return ReviewSuggestionSchema(
            score=score,
            comment=" ".join(comment_parts) or "本单流程完整，可继续补充更主动的服务表达。",
            strengths=strengths[:3] or ["工单基本处理流程完整。"],
            risks=risks[:3] or ["建议在结束前补充一次主动确认。"],
        )

    def _build_timeline(self, ticket) -> list[TicketTimelineStepSchema]:
        steps: list[TicketTimelineStepSchema] = []
        for index, message in enumerate(sorted(ticket.messages, key=lambda item: item.created_at), start=1):
            tone = "default"
            if message.sender == "agent" or "已解决" in message.content or "已接单" in message.content:
                tone = "success"
            if "待用户反馈" in message.content:
                tone = "warning"
            steps.append(
                TicketTimelineStepSchema(
                    id=f"review-step-{index}",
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
        if "已解决" in message.content or "状态" in message.content:
            return "状态流转"
        return "系统记录"
