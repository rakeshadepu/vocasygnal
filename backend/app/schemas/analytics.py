import uuid
from datetime import datetime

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
