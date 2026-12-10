from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LearningProgressOverview(BaseModel):
    total_goals: int = 0
    completed_goals: int = 0
    in_progress_goals: int = 0
    planned_goals: int = 0
    completion_percentage: float = Field(default=0.0, ge=0, le=100)


class LearningHoursAnalytics(BaseModel):
    total_estimated_hours: int = 0
    completed_hours: int = 0
    remaining_hours: int = 0


class LearningResourceAnalytics(BaseModel):
    total_resources: int = 0
    completed_resources: int = 0
    in_progress_resources: int = 0
    planned_resources: int = 0
    completion_percentage: float = Field(default=0.0, ge=0, le=100)


class LearningMilestoneAnalytics(BaseModel):
    total_milestones: int = 0
    completed_milestones: int = 0
    in_progress_milestones: int = 0
    planned_milestones: int = 0
    completion_percentage: float = Field(default=0.0, ge=0, le=100)


class LearningMilestoneHoursAnalytics(BaseModel):
    total_estimated_hours: int = 0
    completed_hours: int = 0
    remaining_hours: int = 0
    completion_percentage: float = Field(default=0.0, ge=0, le=100)


class SkillLearningProgress(BaseModel):
    skill_id: UUID
    skill_name: str
    goal_status: str
    estimated_hours: int
    completed_hours: int
    remaining_hours: int
    total_resources: int
    completed_resources: int
    completion_percentage: float = Field(default=0.0, ge=0, le=100)
    total_milestones: int = 0
    completed_milestones: int = 0
    in_progress_milestones: int = 0
    planned_milestones: int = 0
    milestone_completion_percentage: float = Field(
        default=0.0,
        ge=0,
        le=100,
    )


class RecentLearningActivity(BaseModel):
    activity_type: str
    item_name: str
    status: str
    updated_at: str


class LearningProgressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    candidate_id: UUID
    overview: LearningProgressOverview
    hours: LearningHoursAnalytics
    resources: LearningResourceAnalytics
    skill_progress: list[SkillLearningProgress]
    recent_activity: list[RecentLearningActivity]
    milestones: LearningMilestoneAnalytics
    milestone_hours: LearningMilestoneHoursAnalytics
