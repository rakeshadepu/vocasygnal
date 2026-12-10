from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.skill_prerequisite import SkillPrerequisite
from app.schemas.skill_prerequisite import (
    SkillPrerequisiteCreate,
    SkillPrerequisiteListResponse,
    SkillPrerequisiteResponse,
)
from app.services.skill_prerequisite_service import (
    CircularSkillPrerequisiteError,
    SkillNotFoundError,
    SkillPrerequisiteAlreadyExistsError,
    SkillPrerequisiteService,
)

router = APIRouter(prefix="/skills", tags=["Skills"])


def _serialize_prerequisite(
    relationship: SkillPrerequisite,
) -> SkillPrerequisiteResponse:
    return SkillPrerequisiteResponse(
        skill_id=relationship.skill_id,
        skill_name=relationship.skill.name,
        prerequisite_skill_id=relationship.prerequisite_skill_id,
        prerequisite_skill_name=relationship.prerequisite_skill.name,
    )


@router.post(
    "/prerequisites",
    response_model=SkillPrerequisiteResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_skill_prerequisite(
    payload: SkillPrerequisiteCreate,
    db: Session = Depends(get_db),
) -> SkillPrerequisiteResponse:
    service = SkillPrerequisiteService(db)

    try:
        relationship = service.create_prerequisite(
            skill_id=payload.skill_id,
            prerequisite_skill_id=payload.prerequisite_skill_id,
        )
        return _serialize_prerequisite(relationship)

    except SkillNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from None
    except SkillPrerequisiteAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from None
    except CircularSkillPrerequisiteError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from None


@router.get(
    "/prerequisites",
    response_model=SkillPrerequisiteListResponse,
)
def list_skill_prerequisites(
    db: Session = Depends(get_db),
) -> SkillPrerequisiteListResponse:
    relationships = SkillPrerequisiteService(db).get_all_prerequisites()

    return SkillPrerequisiteListResponse(
        total=len(relationships),
        prerequisites=[_serialize_prerequisite(item) for item in relationships],
    )


@router.get(
    "/{skill_id}/prerequisites",
    response_model=SkillPrerequisiteListResponse,
)
def get_skill_prerequisites(
    skill_id: UUID,
    db: Session = Depends(get_db),
) -> SkillPrerequisiteListResponse:
    service = SkillPrerequisiteService(db)

    try:
        relationships = service.get_skill_prerequisites(skill_id)
    except SkillNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from None

    return SkillPrerequisiteListResponse(
        total=len(relationships),
        prerequisites=[_serialize_prerequisite(item) for item in relationships],
    )


@router.delete(
    "/{skill_id}/prerequisites/{prerequisite_skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_skill_prerequisite(
    skill_id: UUID,
    prerequisite_skill_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    service = SkillPrerequisiteService(db)

    try:
        deleted = service.delete_prerequisite(
            skill_id=skill_id,
            prerequisite_skill_id=prerequisite_skill_id,
        )
    except Exception:
        raise

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prerequisite relationship not found.",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
