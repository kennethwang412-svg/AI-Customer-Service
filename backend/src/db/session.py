from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.config import get_settings
from src.db.models import (
    Base,
    ChatMessage,
    ChatSession,
    KnowledgeChunk,
    KnowledgeDocument,
    QualityReview,
    Ticket,
    TicketMessage,
    User,
    UserProfileMemory,
)

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

SEED_USERS = [
    {
        "id": "u-employee",
        "account": "employee@company.com",
        "password": "password",
        "name": "李晓彤",
        "role": "employee",
        "role_label": "员工",
        "department": "华东销售部",
        "home_route": "/employee",
    },
    {
        "id": "u-agent",
        "account": "agent@company.com",
        "password": "password",
        "name": "张晨",
        "role": "agent",
        "role_label": "坐席",
        "department": "IT 服务台",
        "home_route": "/agent",
    },
    {
        "id": "u-quality",
        "account": "quality@company.com",
        "password": "password",
        "name": "陈敏",
        "role": "quality",
        "role_label": "质检",
        "department": "服务质量组",
        "home_route": "/quality",
    },
    {
        "id": "u-admin",
        "account": "admin@company.com",
        "password": "password",
        "name": "王楠",
        "role": "admin",
        "role_label": "管理员",
        "department": "平台运营部",
        "home_route": "/dashboard",
    },
]

SEED_DOCUMENTS = [
    {
        "id": "doc-018",
        "title": "VPN-远程接入说明.md",
        "status": "已完成",
        "uploader": "李婷",
        "uploaded_at": datetime(2026, 3, 14, 9, 30),
        "tags": "网络权限,VPN",
        "source_type": "markdown",
        "content": (
            "如出现远程访问被拒绝，请先确认 VPN 权限与 MFA 状态。\n\n"
            "若权限同步后仍失败，请检查客户端配置是否被最近更新覆盖。\n\n"
            "推荐在工单转人工前收集报错时间、账号和 MFA 截图。"
        ),
        "chunks": [
            "如出现远程访问被拒绝，请先确认 VPN 权限与 MFA 状态。",
            "若权限同步后仍失败，请检查客户端配置是否被最近更新覆盖。",
            "推荐在工单转人工前收集报错时间、账号和 MFA 截图。",
        ],
    },
    {
        "id": "doc-022",
        "title": "新员工设备领取流程.md",
        "status": "处理中",
        "uploader": "张帆",
        "uploaded_at": datetime(2026, 3, 14, 10, 5),
        "tags": "设备申请,入职",
        "source_type": "markdown",
        "content": "新员工设备申请需由直属主管在 OA 发起审批，IT 在审批完成后准备设备。",
        "chunks": [
            "新员工设备申请需由直属主管在 OA 发起审批。",
            "IT 在审批完成后准备设备并通知领取。",
        ],
    },
    {
        "id": "doc-031",
        "title": "软件许可证续费FAQ.md",
        "status": "失败",
        "uploader": "王楠",
        "uploaded_at": datetime(2026, 3, 13, 17, 42),
        "tags": "软件申请,FAQ",
        "source_type": "markdown",
        "content": "许可证续费文档上传失败，需重新校验 Markdown 格式。",
        "chunks": [],
    },
]

SEED_PROFILE_MEMORIES = [
    {
        "user_id": "u-employee",
        "city": "上海",
        "job_title": "销售运营专员",
        "hire_date": "2025-08-12",
        "common_needs": "网络接入,软件安装,设备申请",
        "historical_preferences": "优先看分步骤操作说明,常用 VPN 和 Outlook",
    }
]

SEED_CHAT_SESSIONS = [
    {
        "id": "cs-001",
        "user_id": "u-employee",
        "title": "Outlook 打不开",
        "created_at": datetime(2026, 3, 14, 9, 10),
        "updated_at": datetime(2026, 3, 14, 9, 18),
        "messages": [
            ("user", "Outlook 打不开，今天一早开始的。", None, datetime(2026, 3, 14, 9, 10)),
            (
                "assistant",
                "已识别为软件故障。请补充是否有报错弹窗，以及是否最近更新过 Office。",
                "意图识别：IT问题 / 软件故障",
                datetime(2026, 3, 14, 9, 11),
            ),
            ("user", "有报错，说加载配置失败，昨天更新过。", None, datetime(2026, 3, 14, 9, 13)),
            (
                "assistant",
                "建议先执行 1.安全模式启动 Outlook 2.禁用最近加载项 3.修复 Office 安装。",
                "短期记忆窗口：2 轮",
                datetime(2026, 3, 14, 9, 18),
            ),
        ],
    },
    {
        "id": "cs-002",
        "user_id": "u-employee",
        "title": "申请安装 Postman",
        "created_at": datetime(2026, 3, 13, 16, 35),
        "updated_at": datetime(2026, 3, 13, 16, 42),
        "messages": [
            ("user", "我需要安装 Postman，可以自己安装吗？", None, datetime(2026, 3, 13, 16, 35)),
            (
                "assistant",
                "已识别为软件申请。根据当前规则，请先确认设备归属和管理员权限状态。",
                "意图识别：IT问题 / 软件申请",
                datetime(2026, 3, 13, 16, 37),
            ),
            ("user", "公司配的笔记本，没有管理员权限。", None, datetime(2026, 3, 13, 16, 39)),
            (
                "assistant",
                "当前建议走标准软件申请流程，提交后由 IT 完成安装。",
                "长期记忆命中：常见诉求类型=软件安装",
                datetime(2026, 3, 13, 16, 42),
            ),
        ],
    },
    {
        "id": "cs-003",
        "user_id": "u-employee",
        "title": "离职设备回收流程",
        "created_at": datetime(2026, 3, 10, 14, 0),
        "updated_at": datetime(2026, 3, 10, 14, 6),
        "messages": [
            ("user", "离职时设备怎么处理？", None, datetime(2026, 3, 10, 14, 0)),
            (
                "assistant",
                "已识别为硬件申请相关流程咨询。请确认离职日期和设备类型。",
                "意图识别：IT问题 / 硬件申请",
                datetime(2026, 3, 10, 14, 1),
            ),
            ("user", "月底离职，设备是公司笔记本和显示器。", None, datetime(2026, 3, 10, 14, 3)),
            (
                "assistant",
                "建议在离职前 3 个工作日提交设备回收单，并按清单交回 IT 服务台。",
                "短期记忆窗口：2 轮",
                datetime(2026, 3, 10, 14, 6),
            ),
        ],
    },
]

SEED_TICKETS = [
    {
        "id": "TK-20260314-021",
        "session_id": "cs-001",
        "user_id": "u-employee",
        "assigned_agent_id": "u-agent",
        "title": "VPN 远程访问被拒绝",
        "category": "权限类",
        "priority": "高",
        "status": "处理中",
        "intent_level1": "权限问题",
        "intent_level2": "网络权限",
        "summary": "员工反馈 VPN 无法接入公司网络，近期需要远程办公，已命中 VPN 使用手册。",
        "created_at": datetime(2026, 3, 14, 9, 12),
        "updated_at": datetime(2026, 3, 14, 9, 26),
        "messages": [
            ("system", "event", "员工从 AI 对话转人工，系统自动附带会话摘要与命中来源。", datetime(2026, 3, 14, 9, 12)),
            ("agent", "event", "张晨已接单，状态更新为处理中。", datetime(2026, 3, 14, 9, 16)),
            ("agent", "reply", "我先帮你核验 VPN 账号状态和 MFA 是否有效，请稍等。", datetime(2026, 3, 14, 9, 18)),
            ("system", "event", "已建议员工重新同步远程访问权限后重试。", datetime(2026, 3, 14, 9, 26)),
        ],
    },
    {
        "id": "TK-20260314-017",
        "session_id": "cs-002",
        "user_id": "u-employee",
        "assigned_agent_id": None,
        "title": "软件许可证续费",
        "category": "流程类",
        "priority": "中",
        "status": "待受理",
        "intent_level1": "IT问题",
        "intent_level2": "软件申请",
        "summary": "员工咨询软件许可证续费流程，当前仍待坐席受理。",
        "created_at": datetime(2026, 3, 14, 10, 2),
        "updated_at": datetime(2026, 3, 14, 10, 2),
        "messages": [
            ("system", "event", "员工提交转人工请求，等待坐席接单。", datetime(2026, 3, 14, 10, 2)),
        ],
    },
    {
        "id": "TK-20260313-042",
        "session_id": "cs-003",
        "user_id": "u-employee",
        "assigned_agent_id": "u-agent",
        "title": "新员工设备申请",
        "category": "流程类",
        "priority": "中",
        "status": "待用户反馈",
        "intent_level1": "IT问题",
        "intent_level2": "硬件申请",
        "summary": "员工咨询设备申请流程，坐席已给出办理步骤，等待员工补充审批信息。",
        "created_at": datetime(2026, 3, 13, 16, 20),
        "updated_at": datetime(2026, 3, 13, 16, 46),
        "messages": [
            ("system", "event", "工单创建成功，已同步会话上下文。", datetime(2026, 3, 13, 16, 20)),
            ("agent", "event", "张晨已接单。", datetime(2026, 3, 13, 16, 24)),
            ("agent", "reply", "请补充直属主管审批单号，我这边继续帮你推进设备准备。", datetime(2026, 3, 13, 16, 46)),
        ],
    },
    {
        "id": "TK-20260312-088",
        "session_id": "cs-001",
        "user_id": "u-employee",
        "assigned_agent_id": "u-agent",
        "title": "Outlook 启动后闪退",
        "category": "故障类",
        "priority": "高",
        "status": "已解决",
        "intent_level1": "IT问题",
        "intent_level2": "软件故障",
        "summary": "员工反馈 Outlook 启动即闪退，坐席指导修复 Office 后恢复。",
        "created_at": datetime(2026, 3, 12, 11, 4),
        "updated_at": datetime(2026, 3, 12, 11, 38),
        "messages": [
            ("system", "event", "工单创建成功，系统附带 Office 故障排查建议。", datetime(2026, 3, 12, 11, 4)),
            ("agent", "event", "张晨已接单。", datetime(2026, 3, 12, 11, 8)),
            ("agent", "reply", "请先修复 Office 安装并重启 Outlook，再反馈结果。", datetime(2026, 3, 12, 11, 12)),
            ("system", "event", "员工确认问题已恢复，工单关闭。", datetime(2026, 3, 12, 11, 38)),
        ],
    },
    {
        "id": "TK-20260312-051",
        "session_id": "cs-002",
        "user_id": "u-employee",
        "assigned_agent_id": "u-agent",
        "title": "共享文件夹无权限访问",
        "category": "权限类",
        "priority": "中",
        "status": "处理中",
        "intent_level1": "权限问题",
        "intent_level2": "其他权限",
        "summary": "员工无法访问团队共享文件夹，已核验账号，待补充权限组信息。",
        "created_at": datetime(2026, 3, 12, 15, 10),
        "updated_at": datetime(2026, 3, 12, 15, 34),
        "messages": [
            ("system", "event", "员工发起共享文件夹权限协助。", datetime(2026, 3, 12, 15, 10)),
            ("agent", "event", "张晨已接单，正在核验权限组。", datetime(2026, 3, 12, 15, 18)),
            ("agent", "reply", "请补充需要访问的具体路径和所属项目组。", datetime(2026, 3, 12, 15, 34)),
        ],
    },
    {
        "id": "TK-20260311-036",
        "session_id": "cs-003",
        "user_id": "u-employee",
        "assigned_agent_id": None,
        "title": "显示器不亮需要维修",
        "category": "故障类",
        "priority": "高",
        "status": "待受理",
        "intent_level1": "IT问题",
        "intent_level2": "硬件维修",
        "summary": "员工反馈显示器黑屏且电源灯闪烁，已提交转人工等待接单。",
        "created_at": datetime(2026, 3, 11, 9, 18),
        "updated_at": datetime(2026, 3, 11, 9, 18),
        "messages": [
            ("system", "event", "员工提交显示器维修请求，等待坐席接单。", datetime(2026, 3, 11, 9, 18)),
        ],
    },
    {
        "id": "TK-20260310-024",
        "session_id": "cs-001",
        "user_id": "u-employee",
        "assigned_agent_id": "u-agent",
        "title": "新员工邮箱权限开通",
        "category": "权限类",
        "priority": "中",
        "status": "待用户反馈",
        "intent_level1": "权限问题",
        "intent_level2": "软件权限",
        "summary": "员工反馈新账号无法访问邮箱，已通知补充员工编号与直属主管信息。",
        "created_at": datetime(2026, 3, 10, 13, 22),
        "updated_at": datetime(2026, 3, 10, 13, 40),
        "messages": [
            ("system", "event", "工单创建后自动附带邮箱权限开通标准流程。", datetime(2026, 3, 10, 13, 22)),
            ("agent", "event", "张晨已接单。", datetime(2026, 3, 10, 13, 28)),
            ("agent", "reply", "请补充员工编号和直属主管审批记录，我继续帮你推进开通。", datetime(2026, 3, 10, 13, 40)),
        ],
    },
]

SEED_QUALITY_REVIEWS = [
    {
        "ticket_id": "TK-20260312-088",
        "reviewer_id": "u-quality",
        "ai_score": 91,
        "ai_comment": "本单响应及时，人工排查步骤明确，闭环完成度较高；可进一步补充预计处理时长说明。",
        "ai_strengths": "响应较及时||存在明确排查步骤||员工已确认恢复",
        "ai_risks": "预计处理时长告知不足||服务表达还能更主动",
        "final_score": 92,
        "final_comment": "人工跟进到位，关闭前完成了结果确认，整体服务表现较好。",
        "reviewed_at": datetime(2026, 3, 13, 10, 20),
        "updated_at": datetime(2026, 3, 13, 10, 20),
    }
]


async def get_db() -> AsyncIterator[AsyncSession]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        existing_users = await session.execute(select(User.id))
        if not existing_users.first():
            session.add_all(User(**user) for user in SEED_USERS)

        existing_docs = await session.execute(select(KnowledgeDocument.id))
        if not existing_docs.first():
            for document in SEED_DOCUMENTS:
                doc = KnowledgeDocument(
                    id=document["id"],
                    title=document["title"],
                    status=document["status"],
                    uploader=document["uploader"],
                    uploaded_at=document["uploaded_at"],
                    tags=document["tags"],
                    source_type=document["source_type"],
                    content=document["content"],
                )
                session.add(doc)
                await session.flush()

                for index, chunk_content in enumerate(document["chunks"], start=1):
                    session.add(
                        KnowledgeChunk(
                            doc_id=doc.id,
                            chunk_index=index,
                            content=chunk_content,
                        )
                    )

        existing_memories = await session.execute(select(UserProfileMemory.user_id))
        if not existing_memories.first():
            session.add_all(UserProfileMemory(**profile) for profile in SEED_PROFILE_MEMORIES)

        existing_sessions = await session.execute(select(ChatSession.id))
        if not existing_sessions.first():
            for raw_session in SEED_CHAT_SESSIONS:
                chat_session = ChatSession(
                    id=raw_session["id"],
                    user_id=raw_session["user_id"],
                    title=raw_session["title"],
                    created_at=raw_session["created_at"],
                    updated_at=raw_session["updated_at"],
                )
                session.add(chat_session)
                await session.flush()

                for sender, content, meta, created_at in raw_session["messages"]:
                    session.add(
                        ChatMessage(
                            session_id=chat_session.id,
                            sender=sender,
                            content=content,
                            meta=meta,
                            created_at=created_at,
                        )
                    )

        existing_ticket_rows = await session.execute(select(Ticket.id))
        existing_ticket_ids = {row[0] for row in existing_ticket_rows.all()}
        for raw_ticket in SEED_TICKETS:
            if raw_ticket["id"] in existing_ticket_ids:
                continue

            ticket = Ticket(
                id=raw_ticket["id"],
                session_id=raw_ticket["session_id"],
                user_id=raw_ticket["user_id"],
                assigned_agent_id=raw_ticket["assigned_agent_id"],
                title=raw_ticket["title"],
                category=raw_ticket["category"],
                priority=raw_ticket["priority"],
                status=raw_ticket["status"],
                intent_level1=raw_ticket["intent_level1"],
                intent_level2=raw_ticket["intent_level2"],
                summary=raw_ticket["summary"],
                created_at=raw_ticket["created_at"],
                updated_at=raw_ticket["updated_at"],
            )
            session.add(ticket)
            await session.flush()
            existing_ticket_ids.add(ticket.id)

            for sender, message_type, content, created_at in raw_ticket["messages"]:
                session.add(
                    TicketMessage(
                        ticket_id=ticket.id,
                        sender=sender,
                        message_type=message_type,
                        content=content,
                        created_at=created_at,
                    )
                )

        existing_review_rows = await session.execute(select(QualityReview.ticket_id))
        existing_review_ticket_ids = {row[0] for row in existing_review_rows.all()}
        for raw_review in SEED_QUALITY_REVIEWS:
            if raw_review["ticket_id"] in existing_review_ticket_ids:
                continue
            session.add(
                QualityReview(
                    ticket_id=raw_review["ticket_id"],
                    reviewer_id=raw_review["reviewer_id"],
                    ai_score=raw_review["ai_score"],
                    ai_comment=raw_review["ai_comment"],
                    ai_strengths=raw_review["ai_strengths"],
                    ai_risks=raw_review["ai_risks"],
                    final_score=raw_review["final_score"],
                    final_comment=raw_review["final_comment"],
                    reviewed_at=raw_review["reviewed_at"],
                    updated_at=raw_review["updated_at"],
                )
            )

        await _cleanup_mock_labels(session)
        await session.commit()


async def close_db() -> None:
    await engine.dispose()


def _strip_mock_prefix(value: str) -> str:
    if value.startswith("[Mock] "):
        return value.replace("[Mock] ", "", 1)
    return value


async def _cleanup_mock_labels(session: AsyncSession) -> None:
    user_rows = await session.execute(select(User))
    for user in user_rows.scalars().all():
        user.name = _strip_mock_prefix(user.name)
        user.role_label = _strip_mock_prefix(user.role_label)
        user.department = _strip_mock_prefix(user.department)

    document_rows = await session.execute(select(KnowledgeDocument))
    for document in document_rows.scalars().all():
        document.uploader = _strip_mock_prefix(document.uploader)
