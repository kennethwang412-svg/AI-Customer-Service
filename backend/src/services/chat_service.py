from __future__ import annotations

from datetime import datetime

import httpx
from openai import AsyncOpenAI

from src.core.config import get_settings
from src.models.auth import UserProfileSchema
from src.models.chat import (
    ChatMessageRequest,
    ChatMessageResponseSchema,
    ChatMessageSchema,
    ChatSessionDetailSchema,
    ChatSessionSummarySchema,
    IntentRecognitionSchema,
    ShortTermMemoryItemSchema,
    SourceReferenceSchema,
    UserMemoryProfileSchema,
)
from src.repositories.chat_repository import ChatRepository
from src.repositories.retrieval_repository import RetrievalRepository

settings = get_settings()

INTENT_RULES = [
    ("IT问题", "硬件故障", ["显示器不亮", "黑屏", "键盘没反应", "鼠标失灵", "没声音", "开不了机", "死机", "蓝屏"]),
    ("IT问题", "硬件维修", ["屏幕碎了", "风扇很响", "电池鼓包", "维修", "修一下", "电脑进水"]),
    ("IT问题", "硬件申请", ["申请显示器", "申请键盘", "申请鼠标", "申请耳机", "换新电脑", "申请设备", "领新设备", "设备"]),
    ("IT问题", "软件故障", ["打不开", "闪退", "崩溃", "报错", "无响应", "卡死", "outlook打不开", "word崩溃", "excel报错"]),
    ("IT问题", "软件申请", ["安装", "申请安装", "需要装", "photoshop", "office", "postman", "软件申请", "装个软件"]),
    ("权限问题", "软件权限", ["没有访问权限", "登录不上", "账号锁定", "oa进不去", "邮箱权限", "账号被禁"]),
    ("权限问题", "硬件权限", ["u盘读不了", "打印机没权限", "usb被禁", "外接设备没反应"]),
    ("权限问题", "网络权限", ["vpn", "远程连接", "wifi连不上", "网络权限", "远程访问被拒", "连不上公司网"]),
    ("权限问题", "其他权限", ["共享文件夹", "gitlab", "svn", "nas", "文件权限", "仓库权限", "没有读写权限"]),
]

AMBIGUITY_KEYWORDS = ["帮我看看", "有问题", "不好用", "出问题了", "怎么办"]
DEFAULT_CLARIFICATION = "请补充你遇到的具体问题现象、报错信息和期望结果。"
NO_DOCUMENT_FALLBACK = "暂未检索到相关知识，请补充具体的设备型号、报错信息或截图，或点击「转人工」由 IT 同事协助处理。"

PROFILE_DOMAIN_RULES = {
    "邮件与账号": ["outlook", "邮箱", "账号", "登录", "oa"],
    "网络接入": ["vpn", "远程", "网络", "wifi", "连接"],
    "软件使用": ["photoshop", "office", "word", "excel", "软件", "安装", "postman"],
    "硬件设备": ["显示器", "键盘", "鼠标", "打印机", "电脑", "笔记本", "耳机", "设备"],
}

PREFERENCE_RULES = {
    "偏好分步骤说明": ["步骤", "怎么处理", "怎么办", "如何"],
    "偏好网络排障": ["vpn", "网络", "wifi", "远程"],
    "偏好软件安装": ["安装", "软件", "office", "postman"],
}


class ChatService:
    def __init__(self, repo: ChatRepository, retrieval_repo: RetrievalRepository):
        self.repo = repo
        self.retrieval_repo = retrieval_repo

    async def create_session(self, current_user: UserProfileSchema) -> ChatSessionDetailSchema:
        session = await self.repo.create_session(user_id=current_user.id)
        profile = await self.repo.get_profile_memory(current_user.id)
        return ChatSessionDetailSchema(
            id=session.id,
            title=session.title,
            updated_at=session.updated_at,
            messages=[],
            profile_memory=self._to_profile_schema(current_user, profile),
            short_term_memory=[],
        )

    async def list_sessions(self, current_user: UserProfileSchema) -> list[ChatSessionSummarySchema]:
        sessions = await self.repo.list_sessions(current_user.id)
        return [
            ChatSessionSummarySchema(
                id=session.id,
                title=session.title,
                updated_at=session.updated_at,
                message_count=len(session.messages),
            )
            for session in sessions
        ]

    async def get_session_detail(
        self,
        current_user: UserProfileSchema,
        session_id: str,
    ) -> ChatSessionDetailSchema:
        session = await self.repo.get_session(current_user.id, session_id)
        if session is None:
            raise FileNotFoundError("会话不存在")

        profile = await self.repo.get_profile_memory(current_user.id)
        messages = sorted(session.messages, key=lambda item: item.created_at)
        short_term = messages[-6:]

        return ChatSessionDetailSchema(
            id=session.id,
            title=session.title,
            updated_at=session.updated_at,
            messages=[
                ChatMessageSchema(
                    id=message.id,
                    sender=message.sender,
                    content=message.content,
                    meta=message.meta,
                    created_at=message.created_at,
                )
                for message in messages
            ],
            profile_memory=self._to_profile_schema(current_user, profile),
            short_term_memory=[
                ShortTermMemoryItemSchema(role=message.sender, content=message.content)
                for message in short_term
            ],
        )

    async def send_message(
        self,
        current_user: UserProfileSchema,
        payload: ChatMessageRequest,
    ) -> ChatMessageResponseSchema:
        session = await self.repo.get_session(current_user.id, payload.session_id)
        if session is None:
            raise FileNotFoundError("会话不存在")

        cleaned_message = payload.message.strip()
        if not cleaned_message:
            raise ValueError("消息不能为空")

        profile = await self.repo.get_profile_memory(current_user.id)
        await self._update_profile_memory(profile, cleaned_message)

        user_message = await self.repo.create_message(
            session_id=session.id,
            sender="user",
            content=cleaned_message,
        )

        history_messages = sorted(session.messages + [user_message], key=lambda item: item.created_at)
        short_term = history_messages[-6:]
        intent = self._recognize_intent(cleaned_message)
        rewritten_query = self._rewrite_query(intent, cleaned_message, current_user, profile, short_term[:-1])

        requires_clarification = False
        clarification_round = 0
        strategy = "rag"
        confidence = 0.0
        sources: list[SourceReferenceSchema] = []

        qa_candidates = await self.retrieval_repo.search_qa_candidates(cleaned_message)
        top_qa = qa_candidates[0] if qa_candidates else None

        if intent.is_ambiguous and payload.clarification_round < settings.clarification_max_rounds:
            assistant_content = intent.clarification_question or DEFAULT_CLARIFICATION
            strategy = "clarification"
            confidence = 0.35
            requires_clarification = True
            clarification_round = payload.clarification_round + 1
        elif top_qa and top_qa["score"] >= settings.qa_direct_threshold:
            assistant_content = top_qa["answer"]
            strategy = "qa_direct"
            confidence = max(top_qa["score"], 0.82)
            sources = [
                SourceReferenceSchema(
                    source_type="qa",
                    title=top_qa["question"],
                    snippet=top_qa["answer"],
                    score=round(confidence, 4),
                )
            ]
        else:
            knowledge_candidates = await self.retrieval_repo.search_knowledge_candidates(rewritten_query)
            sources = [
                SourceReferenceSchema(
                    source_type=item["source_type"],
                    title=item["title"],
                    snippet=item["snippet"],
                    score=item["score"],
                )
                for item in knowledge_candidates
            ]
            if top_qa and top_qa["score"] >= 0.45:
                sources.insert(
                    0,
                    SourceReferenceSchema(
                        source_type="qa",
                        title=top_qa["question"],
                        snippet=top_qa["answer"],
                        score=top_qa["score"],
                    ),
                )

            confidence = round(min(0.93, max((sources[0].score if sources else 0.0), 0.56)), 4)

            if intent.is_ambiguous:
                assistant_content = "目前信息仍不够完整，建议补充设备/软件名称、报错信息和出现时间；如果着急处理，也可以直接转人工。"
                strategy = "clarification_fallback"
            else:
                assistant_content = await self._generate_answer(
                    cleaned_message,
                    intent,
                    rewritten_query,
                    sources,
                )
                strategy = "rag"

        assistant_message = await self.repo.create_message(
            session_id=session.id,
            sender="assistant",
            content=assistant_content,
            meta=self._build_meta(strategy, confidence, intent),
        )
        await self.repo.touch_session(session, title=self._derive_session_title(session.title, cleaned_message))

        return ChatMessageResponseSchema(
            session_id=session.id,
            user_message=self._to_message_schema(user_message),
            assistant_message=self._to_message_schema(assistant_message),
            intent=intent,
            sources=sources,
            confidence=round(confidence, 4),
            strategy=strategy,
            requires_clarification=requires_clarification,
            clarification_round=clarification_round,
            rewritten_query=rewritten_query,
        )

    async def _generate_answer(
        self,
        message: str,
        intent: IntentRecognitionSchema,
        rewritten_query: str,
        sources: list[SourceReferenceSchema],
    ) -> str:
        if sources and settings.dashscope_api_key:
            llm_answer = await self._generate_with_llm(message, intent, rewritten_query, sources)
            if llm_answer:
                return llm_answer

        if not sources:
            return NO_DOCUMENT_FALLBACK

        primary = sources[0]
        secondary = sources[1] if len(sources) > 1 else None
        answer_lines = [
            f"已识别为{intent.intent_level1} / {intent.intent_level2}。",
            f"建议优先参考《{primary.title}》：{primary.snippet}",
        ]
        if secondary:
            answer_lines.append(f"补充依据《{secondary.title}》：{secondary.snippet}")
        answer_lines.append("如仍无法解决，请补充报错截图、发生时间或点击“转人工”。")
        return "\n".join(answer_lines)

    async def _generate_with_llm(
        self,
        message: str,
        intent: IntentRecognitionSchema,
        rewritten_query: str,
        sources: list[SourceReferenceSchema],
    ) -> str | None:
        source_text = "\n".join(
            f"{index}. {item.title} | {item.snippet}" for index, item in enumerate(sources[:3], start=1)
        )
        prompt = (
            "你是企业内部 IT 智能客服助手。回答要简洁、可执行、分步骤，"
            "优先结合给定知识上下文回答，不要编造来源。\n\n"
            f"一级意图：{intent.intent_level1}\n"
            f"二级意图：{intent.intent_level2}\n"
            f"改写后的 Query：{rewritten_query}\n"
            f"用户问题：{message}\n"
            f"知识上下文：\n{source_text}\n"
        )

        try:
            async with httpx.AsyncClient(trust_env=False, timeout=20.0) as http_client:
                client = AsyncOpenAI(
                    api_key=settings.dashscope_api_key,
                    base_url=settings.dashscope_base_url,
                    http_client=http_client,
                )
                response = await client.chat.completions.create(
                    model=settings.llm_model_name,
                    messages=[
                        {"role": "system", "content": "你是企业内部 IT 智能客服助手。"},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                )
        except Exception:
            return None

        content = response.choices[0].message.content if response.choices else None
        if not content:
            return None
        return content.strip()

    async def _update_profile_memory(self, profile, message: str) -> None:
        if profile is None:
            return

        normalized = message.lower()
        common_needs = self._split_csv(profile.common_needs)
        historical_preferences = self._split_csv(profile.historical_preferences)

        for label, keywords in PROFILE_DOMAIN_RULES.items():
            if any(keyword in normalized for keyword in keywords) and label not in common_needs:
                common_needs.append(label)

        for label, keywords in PREFERENCE_RULES.items():
            if any(keyword in normalized for keyword in keywords) and label not in historical_preferences:
                historical_preferences.append(label)

        profile.common_needs = ",".join(common_needs)
        profile.historical_preferences = ",".join(historical_preferences)
        await self.repo.flush()

    def _recognize_intent(self, message: str) -> IntentRecognitionSchema:
        normalized = message.lower().replace(" ", "")
        best_match: tuple[str, str, int] | None = None

        for level1, level2, keywords in INTENT_RULES:
            score = sum(1 for keyword in keywords if keyword.lower().replace(" ", "") in normalized)
            if score <= 0:
                continue
            if best_match is None or score > best_match[2]:
                best_match = (level1, level2, score)

        if best_match is None:
            clarification = DEFAULT_CLARIFICATION
            if any(keyword in normalized for keyword in AMBIGUITY_KEYWORDS):
                clarification = "请补充：1.具体是什么设备或软件 2.出现了什么现象 3.从什么时候开始的"
            return IntentRecognitionSchema(
                intent_level1="通用咨询",
                intent_level2="待澄清",
                is_ambiguous=True,
                clarification_question=clarification,
            )

        return IntentRecognitionSchema(
            intent_level1=best_match[0],
            intent_level2=best_match[1],
            is_ambiguous=False,
            clarification_question=None,
        )

    def _rewrite_query(
        self,
        intent: IntentRecognitionSchema,
        message: str,
        current_user: UserProfileSchema,
        profile,
        history_messages: list,
    ) -> str:
        profile_text = "暂无"
        if profile is not None:
            profile_text = (
                f"姓名:{current_user.name}; 部门:{current_user.department}; 城市:{profile.city}; "
                f"岗位:{profile.job_title}; 常见诉求:{profile.common_needs or '暂无'}; 偏好:{profile.historical_preferences or '暂无'}"
            )

        history_text = "暂无"
        if history_messages:
            history_text = " | ".join(
                f"{self._format_role_label(item.sender)}:{item.content}" for item in history_messages[-6:]
            )

        return (
            f"一级意图:{intent.intent_level1}；二级意图:{intent.intent_level2}；"
            f"长期记忆:{profile_text}；最近对话:{history_text}；当前问题:{message}"
        )

    def _build_meta(
        self,
        strategy: str,
        confidence: float,
        intent: IntentRecognitionSchema,
    ) -> str:
        return (
            f"路径：{self._format_strategy_label(strategy)}"
            f" | 置信度：{confidence:.2f}"
            f" | 意图：{intent.intent_level1} / {intent.intent_level2}"
        )

    def _derive_session_title(self, current_title: str, message: str) -> str:
        if current_title and not current_title.startswith("新会话"):
            return current_title
        return message[:18]

    def _to_message_schema(self, message) -> ChatMessageSchema:
        return ChatMessageSchema(
            id=message.id,
            sender=message.sender,
            content=message.content,
            meta=message.meta,
            created_at=message.created_at,
        )

    def _to_profile_schema(self, current_user: UserProfileSchema, profile) -> UserMemoryProfileSchema:
        return UserMemoryProfileSchema(
            name=current_user.name,
            department=current_user.department,
            city=profile.city if profile else "暂无",
            job_title=profile.job_title if profile else "暂无",
            hire_date=profile.hire_date if profile else "暂无",
            common_needs=self._split_csv(profile.common_needs if profile else ""),
            historical_preferences=self._split_csv(profile.historical_preferences if profile else ""),
        )

    def _split_csv(self, raw: str) -> list[str]:
        return [item.strip() for item in raw.split(",") if item.strip()]

    def _format_role_label(self, role: str) -> str:
        if role == "user":
            return "员工"
        if role == "assistant":
            return "AI"
        if role == "agent":
            return "坐席"
        return "系统"

    def _format_strategy_label(self, strategy: str) -> str:
        mapping = {
            "qa_direct": "QA 直答",
            "clarification": "模糊追问",
            "clarification_fallback": "澄清失败建议转人工",
            "rag": "检索生成",
        }
        return mapping.get(strategy, strategy)
