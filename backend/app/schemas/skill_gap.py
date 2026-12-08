import uuid

from pydantic import BaseModel

from app.schemas.job import JobResponse


class SkillGapItem(BaseModel):
    skill_name: str
    jobs_requiring_skill: int
    demand_percentage: float
    priority: str
    example_jobs: list[JobResponse]


class CandidateSkillGapResponse(BaseModel):
    candidate_id: uuid.UUID
    candidate_skills: list[str]
    jobs_analyzed: int
    skill_gaps: list[SkillGapItem]
