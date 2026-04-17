from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import KnowledgeDocument

QA_LIBRARY = [
    {
        "question": "安装失败怎么办",
        "answer": "建议先确认设备是否有管理员权限，再检查安装包版本是否与系统兼容；若仍失败，请附上报错截图后转人工处理。",
        "intent_level1": "IT问题",
        "intent_level2": "软件申请",
    },
    {
        "question": "入职新员工怎么领设备",
        "answer": "新员工设备需由直属主管先在 OA 发起审批，审批通过后由 IT 服务台准备并通知领取。",
        "intent_level1": "IT问题",
        "intent_level2": "硬件申请",
    },
    {
        "question": "VPN 连不上公司网怎么办",
        "answer": "请先确认 VPN 权限和 MFA 状态，再检查客户端配置是否被最近更新覆盖；若仍失败，请补充报错时间和截图。",
        "intent_level1": "权限问题",
        "intent_level2": "网络权限",
    },
    {
        "question": "软件许可证过期怎么续费",
        "answer": "请先确认软件名称和许可证到期时间，再按标准软件续费流程提交申请，审批通过后由 IT 或采购协助续费。",
        "intent_level1": "IT问题",
        "intent_level2": "软件申请",
    },
]


class RetrievalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_qa_candidates(self, query: str, limit: int = 3) -> list[dict]:
        results = []
        for item in QA_LIBRARY:
            score = self._similarity(query, item["question"])
            if score <= 0:
                continue
            results.append({**item, "score": round(score, 4)})

        return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]

    async def search_knowledge_candidates(self, query: str, limit: int = 3) -> list[dict]:
        result = await self.db.execute(
            select(KnowledgeDocument)
            .options(selectinload(KnowledgeDocument.chunks))
            .where(KnowledgeDocument.status == "已完成")
        )
        documents = list(result.scalars().all())

        vector_ranked: list[dict] = []
        keyword_ranked: list[dict] = []

        for document in documents:
            tag_text = document.tags.replace(",", " ")
            for chunk in document.chunks:
                vector_score = self._similarity(query, chunk.content)
                keyword_score = self._keyword_score(query, f"{document.title} {tag_text} {chunk.content}")
                if vector_score <= 0 and keyword_score <= 0:
                    continue

                payload = {
                    "source_type": "knowledge",
                    "title": document.title,
                    "snippet": chunk.content,
                    "vector_score": vector_score,
                    "keyword_score": keyword_score,
                }
                vector_ranked.append(payload)
                keyword_ranked.append(payload)

        vector_ranked.sort(key=lambda item: item["vector_score"], reverse=True)
        keyword_ranked.sort(key=lambda item: item["keyword_score"], reverse=True)

        fused: dict[tuple[str, str], dict] = {}
        for rank, item in enumerate(vector_ranked[:10], start=1):
            key = (item["title"], item["snippet"])
            fused.setdefault(key, {**item, "rrf_score": 0.0})
            fused[key]["rrf_score"] += 1 / (60 + rank)

        for rank, item in enumerate(keyword_ranked[:10], start=1):
            key = (item["title"], item["snippet"])
            fused.setdefault(key, {**item, "rrf_score": 0.0})
            fused[key]["rrf_score"] += 1 / (60 + rank)

        candidates = list(fused.values())
        candidates.sort(
            key=lambda item: (
                item["rrf_score"] + item["vector_score"] * 0.45 + item["keyword_score"] * 0.35
            ),
            reverse=True,
        )

        return [
            {
                "source_type": item["source_type"],
                "title": item["title"],
                "snippet": item["snippet"],
                "score": round(
                    min(0.99, item["rrf_score"] * 20 + item["vector_score"] * 0.45 + item["keyword_score"] * 0.35),
                    4,
                ),
            }
            for item in candidates[:limit]
        ]

    def _keyword_score(self, query: str, text: str) -> float:
        query_terms = self._extract_terms(query)
        text_terms = self._extract_terms(text)
        if not query_terms or not text_terms:
            return 0.0
        overlap = len(query_terms & text_terms)
        return overlap / len(query_terms)

    def _similarity(self, left: str, right: str) -> float:
        left_terms = self._extract_terms(left)
        right_terms = self._extract_terms(right)
        if not left_terms or not right_terms:
            return 0.0

        overlap = len(left_terms & right_terms)
        if overlap == 0:
            return 0.0

        base = overlap / max(len(left_terms), len(right_terms))
        normalized_left = self._normalize(left)
        normalized_right = self._normalize(right)
        if normalized_left in normalized_right or normalized_right in normalized_left:
            base += 0.25
        return min(0.99, base)

    def _extract_terms(self, text: str) -> set[str]:
        normalized = self._normalize(text)
        return set(re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]{1,2}", normalized))

    def _normalize(self, text: str) -> str:
        return re.sub(r"\s+", "", text.strip().lower())
