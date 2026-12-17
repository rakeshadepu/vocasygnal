from datetime import UTC, datetime
from typing import NoReturn
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.job_application import JobApplication
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.interview_round_repository import InterviewRoundRepository
from app.repositories.technical_assessment_repository import (
    TechnicalAssessmentRepository,
)
from app.schemas.interview_assessment import (
    UpcomingInterviewAssessmentResponse,
)
from app.schemas.interview_round import (
    InterviewRoundCreate,
    InterviewRoundListResponse,
    InterviewRoundResponse,
    InterviewRoundUpdate,
)
from app.schemas.technical_assessment import (
    TechnicalAssessmentCreate,
    TechnicalAssessmentListResponse,
    TechnicalAssessmentResponse,
    TechnicalAssessmentUpdate,
)
from app.services.interview_round_service import (
    DuplicateInterviewRoundError,
    InterviewRoundNotFoundError,
    InterviewRoundService,
)
from app.services.job_application_service import (
    ApplicationCandidateNotFoundError,
    JobApplicationNotFoundError,
)
from app.services.technical_assessment_service import (
    TechnicalAssessmentNotFoundError,
    TechnicalAssessmentService,
)

router = APIRouter(
    prefix="/candidates/{candidate_id}",
    tags=["Interview & Assessment Management"],
)


def raise_application_errors(exc: Exception) -> NoReturn:
    if isinstance(exc, ApplicationCandidateNotFoundError):
        raise HTTPException(404, "Candidate not found") from None

    if isinstance(exc, JobApplicationNotFoundError):
        raise HTTPException(404, "Application not found") from None

    raise exc


# ---------------------------------------------------------------------------
# Interview rounds
# ---------------------------------------------------------------------------


@router.post(
    "/applications/{application_id}/interviews",
    response_model=InterviewRoundResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_interview(
    candidate_id: UUID,
    application_id: UUID,
    data: InterviewRoundCreate,
    db: Session = Depends(get_db),
) -> InterviewRoundResponse:
    try:
        result = InterviewRoundService(db).create(
            candidate_id,
            application_id,
            data,
        )
        return InterviewRoundResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except DuplicateInterviewRoundError:
        raise HTTPException(
            409,
            "An interview with this round number already exists",
        ) from None


@router.get(
    "/applications/{application_id}/interviews",
    response_model=InterviewRoundListResponse,
)
def list_interviews(
    candidate_id: UUID,
    application_id: UUID,
    db: Session = Depends(get_db),
) -> InterviewRoundListResponse:
    try:
        items = InterviewRoundService(db).list(candidate_id, application_id)
        return InterviewRoundListResponse(
            items=[InterviewRoundResponse.model_validate(item) for item in items],
            total=len(items),
        )
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)


@router.get(
    "/applications/{application_id}/interviews/{interview_id}",
    response_model=InterviewRoundResponse,
)
def get_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    db: Session = Depends(get_db),
) -> InterviewRoundResponse:
    try:
        result = InterviewRoundService(db).get(
            candidate_id,
            application_id,
            interview_id,
        )
        return InterviewRoundResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except InterviewRoundNotFoundError:
        raise HTTPException(404, "Interview not found") from None


@router.patch(
    "/applications/{application_id}/interviews/{interview_id}",
    response_model=InterviewRoundResponse,
)
def update_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    data: InterviewRoundUpdate,
    db: Session = Depends(get_db),
) -> InterviewRoundResponse:
    try:
        result = InterviewRoundService(db).update(
            candidate_id,
            application_id,
            interview_id,
            data,
        )
        return InterviewRoundResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except InterviewRoundNotFoundError:
        raise HTTPException(404, "Interview not found") from None
    except DuplicateInterviewRoundError:
        raise HTTPException(409, "Interview round number already exists") from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.delete(
    "/applications/{application_id}/interviews/{interview_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_interview(
    candidate_id: UUID,
    application_id: UUID,
    interview_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    try:
        InterviewRoundService(db).delete(
            candidate_id,
            application_id,
            interview_id,
        )
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except InterviewRoundNotFoundError:
        raise HTTPException(404, "Interview not found") from None


# ---------------------------------------------------------------------------
# Technical assessments
# ---------------------------------------------------------------------------


@router.post(
    "/applications/{application_id}/assessments",
    response_model=TechnicalAssessmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_assessment(
    candidate_id: UUID,
    application_id: UUID,
    data: TechnicalAssessmentCreate,
    db: Session = Depends(get_db),
) -> TechnicalAssessmentResponse:
    try:
        result = TechnicalAssessmentService(db).create(
            candidate_id,
            application_id,
            data,
        )
        return TechnicalAssessmentResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)


@router.get(
    "/applications/{application_id}/assessments",
    response_model=TechnicalAssessmentListResponse,
)
def list_assessments(
    candidate_id: UUID,
    application_id: UUID,
    db: Session = Depends(get_db),
) -> TechnicalAssessmentListResponse:
    try:
        items = TechnicalAssessmentService(db).list(candidate_id, application_id)
        return TechnicalAssessmentListResponse(
            items=[TechnicalAssessmentResponse.model_validate(item) for item in items],
            total=len(items),
        )
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)


@router.get(
    "/applications/{application_id}/assessments/{assessment_id}",
    response_model=TechnicalAssessmentResponse,
)
def get_assessment(
    candidate_id: UUID,
    application_id: UUID,
    assessment_id: UUID,
    db: Session = Depends(get_db),
) -> TechnicalAssessmentResponse:
    try:
        result = TechnicalAssessmentService(db).get(
            candidate_id,
            application_id,
            assessment_id,
        )
        return TechnicalAssessmentResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except TechnicalAssessmentNotFoundError:
        raise HTTPException(404, "Assessment not found") from None


@router.patch(
    "/applications/{application_id}/assessments/{assessment_id}",
    response_model=TechnicalAssessmentResponse,
)
def update_assessment(
    candidate_id: UUID,
    application_id: UUID,
    assessment_id: UUID,
    data: TechnicalAssessmentUpdate,
    db: Session = Depends(get_db),
) -> TechnicalAssessmentResponse:
    try:
        result = TechnicalAssessmentService(db).update(
            candidate_id,
            application_id,
            assessment_id,
            data,
        )
        return TechnicalAssessmentResponse.model_validate(result)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except TechnicalAssessmentNotFoundError:
        raise HTTPException(404, "Assessment not found") from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.delete(
    "/applications/{application_id}/assessments/{assessment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_assessment(
    candidate_id: UUID,
    application_id: UUID,
    assessment_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    try:
        TechnicalAssessmentService(db).delete(
            candidate_id,
            application_id,
            assessment_id,
        )
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except (ApplicationCandidateNotFoundError, JobApplicationNotFoundError) as exc:
        raise_application_errors(exc)
    except TechnicalAssessmentNotFoundError:
        raise HTTPException(404, "Assessment not found") from None


# ---------------------------------------------------------------------------
# Combined upcoming schedule
# ---------------------------------------------------------------------------


@router.get(
    "/interview-assessments/upcoming",
    response_model=UpcomingInterviewAssessmentResponse,
)
def get_upcoming_interview_assessments(
    candidate_id: UUID,
    db: Session = Depends(get_db),
) -> UpcomingInterviewAssessmentResponse:
    if CandidateRepository(db).get_by_id(candidate_id) is None:
        raise HTTPException(404, "Candidate not found") from None

    application_ids = list(
        db.scalars(
            select(JobApplication.id).where(JobApplication.candidate_id == candidate_id)
        ).all()
    )

    now = datetime.now(UTC)

    interviews = InterviewRoundRepository(db).list_upcoming(
        application_ids,
        now,
    )
    assessments = TechnicalAssessmentRepository(db).list_upcoming(
        application_ids,
        now,
    )

    return UpcomingInterviewAssessmentResponse(
        interviews=[InterviewRoundResponse.model_validate(item) for item in interviews],
        assessments=[
            TechnicalAssessmentResponse.model_validate(item) for item in assessments
        ],
    )
