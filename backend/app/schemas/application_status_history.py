from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

ApplicationStatusValue = Literal[
    "applied",
    "assessment",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
]


class ApplicationStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    previous_status: ApplicationStatusValue | None
    new_status: ApplicationStatusValue
    created_at: datetime


class ApplicationStatusHistoryListResponse(BaseModel):
    items: list[ApplicationStatusHistoryResponse]
    total: int
