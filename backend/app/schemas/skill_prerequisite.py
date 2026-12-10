import uuid

from pydantic import BaseModel, ConfigDict, Field


class SkillPrerequisiteCreate(BaseModel):
    skill_id: uuid.UUID
    prerequisite_skill_id: uuid.UUID


class SkillPrerequisiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_id: uuid.UUID
    skill_name: str
    prerequisite_skill_id: uuid.UUID
    prerequisite_skill_name: str


class SkillPrerequisiteListResponse(BaseModel):
    total: int
    prerequisites: list[SkillPrerequisiteResponse] = Field(default_factory=list)
