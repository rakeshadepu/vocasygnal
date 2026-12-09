from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.learning_resource import (
    LearningResourceCreate,
    LearningResourceResponse,
    ResourceCostType,
    ResourceDifficulty,
    ResourceType,
)
from app.services.learning_resource_service import LearningResourceService

router = APIRouter(
    prefix="/learning-resources",
    tags=["Learning Resources"],
)


@router.post(
    "",
    response_model=LearningResourceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_learning_resource(
    payload: LearningResourceCreate,
    db: Session = Depends(get_db),
) -> LearningResourceResponse:
    service = LearningResourceService(db)
    return service.create_resource(payload)


@router.get(
    "",
    response_model=list[LearningResourceResponse],
)
def get_learning_resources(
    resource_type: Annotated[ResourceType | None, Query()] = None,
    difficulty: Annotated[ResourceDifficulty | None, Query()] = None,
    cost_type: Annotated[ResourceCostType | None, Query()] = None,
    db: Session = Depends(get_db),
) -> list[LearningResourceResponse]:
    service = LearningResourceService(db)
    return service.get_resources(
        resource_type=resource_type,
        difficulty=difficulty,
        cost_type=cost_type,
    )
