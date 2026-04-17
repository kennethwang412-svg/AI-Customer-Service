from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta

from src.models.dashboard import (
    DashboardCategorySchema,
    DashboardKpiSchema,
    DashboardLowConfidenceItemSchema,
    DashboardScoreBandSchema,
    DashboardStatusDistributionItemSchema,
    DashboardSummarySchema,
    DashboardTrendSchema,
)
from src.repositories.dashboard_repository import DashboardRepository


class DashboardService:
    def __init__(self, repo: DashboardRepository):
        self.repo = repo

    async def get_summary(self) -> DashboardSummarySchema:
        sessions = await self.repo.list_sessions()
        documents = await self.repo.list_documents()
        tickets = await self.repo.list_tickets()

        total_sessions = len(sessions)
        total_tickets = len(tickets)
        direct_session_count = max(total_sessions - len({ticket.session_id for ticket in tickets}), 0)
        transfer_rate = self._calculate_percentage(total_tickets, total_sessions)
        direct_rate = self._calculate_percentage(direct_session_count, total_sessions)

        hit_ticket_count = sum(1 for ticket in tickets if self._has_knowledge_hit(ticket))
        first_response_minutes = self._collect_first_response_minutes(tickets)
        resolved_durations = self._collect_resolved_durations(tickets)
        resolved_tickets = [ticket for ticket in tickets if self._is_resolved(ticket)]
        review_scores = [self._get_review_score(ticket) for ticket in resolved_tickets]

        main_kpi = DashboardKpiSchema(
            label="转人工率",
            value=self._format_percentage(transfer_rate),
            hint=f"共 {total_tickets} 单转人工 / {total_sessions} 个会话",
            accent="primary",
        )
        side_kpis = [
            DashboardKpiSchema(
                label="工单总量",
                value=str(total_tickets),
                hint=f"待处理 {sum(1 for ticket in tickets if not self._is_resolved(ticket))} 单",
                accent="primary",
            ),
            DashboardKpiSchema(
                label="AI 直达率",
                value=self._format_percentage(direct_rate),
                hint=f"直接闭环 {direct_session_count} 个会话",
                accent="success",
            ),
            DashboardKpiSchema(
                label="知识命中率",
                value=self._format_percentage(self._calculate_percentage(hit_ticket_count, total_tickets)),
                hint=f"命中知识 {hit_ticket_count} 单",
                accent="success",
            ),
            DashboardKpiSchema(
                label="首次响应时长",
                value=self._format_duration(first_response_minutes),
                hint=f"已覆盖 {len(first_response_minutes)} 单",
                accent="success",
            ),
            DashboardKpiSchema(
                label="平均解决时长",
                value=self._format_duration(resolved_durations),
                hint=f"已解决 {len(resolved_durations)} 单",
                accent="warning",
            ),
            DashboardKpiSchema(
                label="质检均分",
                value=self._format_score(review_scores),
                hint=f"已纳入 {len(review_scores)} 单",
                accent="success",
            ),
        ]

        status_distribution = self._build_status_distribution(tickets)
        review_distribution = self._build_review_distribution(review_scores)

        if documents:
            available_docs = sum(1 for document in documents if document.status == "已完成")
            side_kpis[2].hint = f"已完成文档 {available_docs} / {len(documents)} 篇"

        return DashboardSummarySchema(
            main_kpi=main_kpi,
            side_kpis=side_kpis,
            status_distribution=status_distribution,
            review_distribution=review_distribution,
        )

    async def get_trends(self) -> list[DashboardTrendSchema]:
        sessions = await self.repo.list_sessions()
        tickets = await self.repo.list_tickets()
        anchor_day = self._resolve_anchor_day(sessions=sessions, tickets=tickets)

        session_counts = Counter(session.updated_at.date() for session in sessions)
        ticket_counts = Counter(ticket.created_at.date() for ticket in tickets)
        ticket_session_ids_by_day: dict[date, set[str]] = {}
        for ticket in tickets:
            ticket_session_ids_by_day.setdefault(ticket.created_at.date(), set()).add(ticket.session_id)

        results: list[DashboardTrendSchema] = []
        for offset in range(6, -1, -1):
            current_day = anchor_day - timedelta(days=offset)
            total_sessions = session_counts.get(current_day, 0)
            direct_sessions = total_sessions - len(ticket_session_ids_by_day.get(current_day, set()))
            results.append(
                DashboardTrendSchema(
                    label=current_day.strftime("%m-%d"),
                    date=current_day.isoformat(),
                    ticket_count=ticket_counts.get(current_day, 0),
                    ai_direct_rate=self._calculate_percentage(max(direct_sessions, 0), total_sessions),
                )
            )
        return results

    async def get_categories(self) -> list[DashboardCategorySchema]:
        tickets = await self.repo.list_tickets()
        total = len(tickets)
        counts = Counter(ticket.category for ticket in tickets)
        results = [
            DashboardCategorySchema(
                label=label,
                count=count,
                percentage=self._calculate_percentage(count, total),
            )
            for label, count in counts.most_common()
        ]
        return results

    async def get_low_confidence_items(self) -> list[DashboardLowConfidenceItemSchema]:
        tickets = await self.repo.list_tickets()
        open_tickets = [ticket for ticket in tickets if not self._is_resolved(ticket)]
        open_tickets.sort(key=self._estimate_low_confidence)
        return [
            DashboardLowConfidenceItemSchema(
                ticket_id=ticket.id,
                question=ticket.title,
                confidence=round(self._estimate_low_confidence(ticket), 2),
                category=ticket.intent_level2 if ticket.intent_level2 != "待澄清" else ticket.category,
                status=ticket.status,
            )
            for ticket in open_tickets[:5]
        ]

    def _build_status_distribution(self, tickets) -> list[DashboardStatusDistributionItemSchema]:
        total = len(tickets)
        order = ["待受理", "处理中", "待用户反馈", "已解决"]
        counts = Counter(ticket.status for ticket in tickets)
        results: list[DashboardStatusDistributionItemSchema] = []
        for label in order:
            if counts.get(label, 0) == 0:
                continue
            results.append(
                DashboardStatusDistributionItemSchema(
                    label=label,
                    count=counts[label],
                    percentage=self._calculate_percentage(counts[label], total),
                )
            )

        for label, count in counts.items():
            if label in order:
                continue
            results.append(
                DashboardStatusDistributionItemSchema(
                    label=label,
                    count=count,
                    percentage=self._calculate_percentage(count, total),
                )
            )
        return results

    def _build_review_distribution(self, scores: list[int]) -> list[DashboardScoreBandSchema]:
        total = len(scores)
        bands = [
            ("90+", sum(1 for score in scores if score >= 90)),
            ("80-89", sum(1 for score in scores if 80 <= score < 90)),
            ("低于80", sum(1 for score in scores if score < 80)),
        ]
        return [
            DashboardScoreBandSchema(
                label=label,
                count=count,
                percentage=self._calculate_percentage(count, total),
            )
            for label, count in bands
        ]

    def _collect_first_response_minutes(self, tickets) -> list[int]:
        response_minutes: list[int] = []
        for ticket in tickets:
            agent_messages = [
                message
                for message in sorted(ticket.messages, key=lambda item: item.created_at)
                if message.sender == "agent"
            ]
            if not agent_messages:
                continue
            delta = agent_messages[0].created_at - ticket.created_at
            response_minutes.append(max(0, int(delta.total_seconds() // 60)))
        return response_minutes

    def _collect_resolved_durations(self, tickets) -> list[int]:
        durations: list[int] = []
        for ticket in tickets:
            if not self._is_resolved(ticket):
                continue
            resolved_at = ticket.resolved_at or ticket.updated_at
            delta = resolved_at - ticket.created_at
            durations.append(max(0, int(delta.total_seconds() // 60)))
        return durations

    def _has_knowledge_hit(self, ticket) -> bool:
        summary = ticket.summary or ""
        if "命中" in summary or "知识" in summary:
            return True

        for message in ticket.messages:
            if "命中来源" in message.content or "知识" in message.content:
                return True

        return False

    def _is_resolved(self, ticket) -> bool:
        return ticket.status == "已解决" or ticket.resolved_at is not None

    def _get_review_score(self, ticket) -> int:
        review = ticket.quality_review
        if review:
            if review.final_score is not None:
                return int(review.final_score)
            return int(review.ai_score)
        return self._estimate_quality_score(ticket)

    def _estimate_quality_score(self, ticket) -> int:
        score = 74
        messages = sorted(ticket.messages, key=lambda item: item.created_at)
        agent_replies = [item for item in messages if item.sender == "agent" and item.message_type == "reply"]
        if ticket.assigned_agent_id:
            score += 6
        if agent_replies:
            score += 8
        if len(agent_replies) >= 2:
            score += 4
        if any("待用户反馈" in item.content for item in messages):
            score += 3
        if self._is_resolved(ticket):
            duration = (ticket.resolved_at or ticket.updated_at) - ticket.created_at
            if duration.total_seconds() <= 2 * 60 * 60:
                score += 5
        latest_reply = " ".join(item.content for item in agent_replies[-2:])
        if latest_reply and ("请" in latest_reply or "建议" in latest_reply):
            score += 2
        return min(96, max(68, score))

    def _estimate_low_confidence(self, ticket) -> float:
        score = 0.62
        if ticket.assigned_agent_id is None:
            score -= 0.08
        if ticket.status == "待受理":
            score -= 0.06
        elif ticket.status == "处理中":
            score -= 0.04
        elif ticket.status == "待用户反馈":
            score -= 0.02

        if ticket.category == "故障类":
            score -= 0.04
        elif ticket.category == "权限类":
            score -= 0.03

        if ticket.priority == "高":
            score -= 0.03
        return max(0.41, min(0.68, score))

    def _resolve_anchor_day(self, *, sessions, tickets) -> date:
        candidates: list[datetime] = [session.updated_at for session in sessions] + [
            ticket.created_at for ticket in tickets
        ]
        if not candidates:
            return datetime.utcnow().date()
        return max(candidates).date()

    def _calculate_percentage(self, numerator: int, denominator: int) -> float:
        if denominator <= 0:
            return 0.0
        return round((numerator / denominator) * 100, 1)

    def _format_percentage(self, value: float) -> str:
        return f"{value:.1f}%"

    def _format_duration(self, durations: list[int]) -> str:
        if not durations:
            return "--"

        average_minutes = sum(durations) / len(durations)
        if average_minutes >= 60:
            hours = average_minutes / 60
            return f"{hours:.1f} 小时"
        return f"{round(average_minutes)} 分钟"

    def _format_score(self, scores: list[int]) -> str:
        if not scores:
            return "--"
        return f"{sum(scores) / len(scores):.1f}"
