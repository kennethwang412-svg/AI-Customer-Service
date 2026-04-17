from __future__ import annotations

from pydantic import BaseModel


class DashboardKpiSchema(BaseModel):
    label: str
    value: str
    hint: str
    accent: str = "primary"


class DashboardStatusDistributionItemSchema(BaseModel):
    label: str
    count: int
    percentage: float


class DashboardScoreBandSchema(BaseModel):
    label: str
    count: int
    percentage: float


class DashboardSummarySchema(BaseModel):
    main_kpi: DashboardKpiSchema
    side_kpis: list[DashboardKpiSchema]
    status_distribution: list[DashboardStatusDistributionItemSchema]
    review_distribution: list[DashboardScoreBandSchema]


class DashboardTrendSchema(BaseModel):
    label: str
    date: str
    ticket_count: int
    ai_direct_rate: float


class DashboardCategorySchema(BaseModel):
    label: str
    count: int
    percentage: float


class DashboardLowConfidenceItemSchema(BaseModel):
    ticket_id: str
    question: str
    confidence: float
    category: str
    status: str
