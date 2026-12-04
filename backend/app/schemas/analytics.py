import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class SkillDemandItem(BaseModel):
    skill_id: uuid.UUID
    skill_name: str
    category: str | None
    job_count: int


class SkillDemandResponse(BaseModel):
    items: list[SkillDemandItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class SkillCategoryItem(BaseModel):
    category: str
    skill_count: int
    job_count: int


class SkillCategoryResponse(BaseModel):
    items: list[SkillCategoryItem]


class SkillStatisticsResponse(BaseModel):
    skill_id: uuid.UUID
    skill_name: str
    category: str | None
    job_count: int
    first_seen_at: datetime


class TrendDataPoint(BaseModel):
    period: datetime
    count: int


class JobTrendsResponse(BaseModel):
    granularity: Literal["day", "week", "month"]
    items: list[TrendDataPoint]
    total: int


class SkillTrendsResponse(BaseModel):
    skill_name: str
    granularity: Literal["day", "week", "month"]
    items: list[TrendDataPoint]
    total: int


class DashboardOverview(BaseModel):
    total_jobs: int
    total_companies: int
    total_skills: int


class JobActivity(BaseModel):
    last_7_days: int
    last_30_days: int


class DashboardSkillItem(BaseModel):
    skill_name: str
    category: str | None
    job_count: int


class DashboardLocationItem(BaseModel):
    location: str
    job_count: int


class EmploymentTypeItem(BaseModel):
    employment_type: str
    job_count: int


class DashboardResponse(BaseModel):
    overview: DashboardOverview
    job_activity: JobActivity
    top_skills: list[DashboardSkillItem]
    top_locations: list[DashboardLocationItem]
    employment_types: list[EmploymentTypeItem]


class MarketInsight(BaseModel):
    category: Literal[
        "skill",
        "location",
        "employment_type",
        "market_activity",
    ]
    direction: Literal["up", "down", "new", "info"]
    priority: Literal["high", "medium", "low"]
    title: str
    description: str
    current_value: int | None = None
    previous_value: int | None = None
    change_percent: float | None = None


class MarketInsightsResponse(BaseModel):
    period_start: datetime
    period_end: datetime
    summary: str
    insights: list[MarketInsight]
