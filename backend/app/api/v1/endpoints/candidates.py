import uuid
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.candidate import (
    CandidateCreate,
    CandidateResponse,
    CandidateSkillCreate,
    CandidateSkillResponse,
    CandidateSkillUpdate,
    CandidateUpdate,
)
from app.schemas.job import CandidateJobRecommendationResponse
from app.schemas.learning_milestone import (
    LearningMilestoneCreate,
    LearningMilestoneResponse,
    LearningMilestoneUpdate,
)
from app.schemas.learning_progress import LearningProgressResponse
from app.schemas.learning_resource import (
    LearningResourceProgressResponse,
    LearningResourceProgressUpdate,
    LearningResourceRecommendationResponse,
)
from app.schemas.learning_roadmap import (
    LearningGoalResponse,
    LearningGoalUpdate,
    LearningRoadmapResponse,
)
from app.schemas.next_skill import NextSkillRecommendationResponse
from app.schemas.recommendation_evaluation import (
    RecommendationEvaluationResponse,
)
from app.schemas.recommendation_explanation import (
    RecommendationExplanationResponse,
)
from app.schemas.recommendation_feedback import (
    RecommendationFeedbackCreate,
    RecommendationFeedbackListResponse,
    RecommendationFeedbackResponse,
)
from app.schemas.skill_gap import CandidateSkillGapResponse
from app.services.candidate_service import (
    CandidateAlreadyExistsError,
    CandidateNotFoundError,
    CandidateService,
    CandidateSkillNotFoundError,
    DuplicateCandidateSkillError,
    UnsupportedSkillError,
)
from app.services.learning_milestone_service import LearningMilestoneService
from app.services.learning_progress_service import LearningProgressService
from app.services.learning_resource_service import LearningResourceService
from app.services.learning_roadmap_service import (
    LearningGoalIncompleteMilestonesError,
    LearningGoalNotFoundError,
    LearningRoadmapService,
)
from app.services.next_skill_service import NextSkillRecommendationService
from app.services.recommendation_evaluation_service import (
    RecommendationEvaluationService,
)
from app.services.recommendation_feedback_service import (
    FeedbackCandidateNotFoundError,
    FeedbackJobNotFoundError,
    RecommendationFeedbackNotFoundError,
    RecommendationFeedbackService,
)
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post(
    "",
    response_model=CandidateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_candidate(
    data: CandidateCreate,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    try:
        candidate = CandidateService(db).create_candidate(data)
        return CandidateResponse.model_validate(candidate)

    except CandidateAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="A candidate with this email already exists",
        ) from None


@router.get(
    "",
    response_model=list[CandidateResponse],
)
def list_candidates(
    db: Session = Depends(get_db),
) -> list[CandidateResponse]:
    candidates = CandidateService(db).list_candidates()
    return [CandidateResponse.model_validate(candidate) for candidate in candidates]


@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse,
)
def get_candidate(
    candidate_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    try:
        candidate = CandidateService(db).get_candidate(candidate_id)
        return CandidateResponse.model_validate(candidate)

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None


@router.patch(
    "/{candidate_id}",
    response_model=CandidateResponse,
)
def update_candidate(
    candidate_id: uuid.UUID,
    data: CandidateUpdate,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    try:
        candidate = CandidateService(db).update_candidate(
            candidate_id,
            data,
        )
        return CandidateResponse.model_validate(candidate)

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except CandidateAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="A candidate with this email already exists",
        ) from None

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


@router.delete(
    "/{candidate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_candidate(
    candidate_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> None:
    try:
        CandidateService(db).delete_candidate(candidate_id)

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None


@router.post(
    "/{candidate_id}/skills",
    response_model=CandidateSkillResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_candidate_skill(
    candidate_id: uuid.UUID,
    data: CandidateSkillCreate,
    db: Session = Depends(get_db),
) -> CandidateSkillResponse:
    try:
        candidate_skill = CandidateService(db).add_skill(
            candidate_id,
            data,
        )
        return CandidateSkillResponse.model_validate(candidate_skill)

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except UnsupportedSkillError:
        raise HTTPException(
            status_code=422,
            detail="Skill is not in the supported skill catalog",
        ) from None

    except DuplicateCandidateSkillError:
        raise HTTPException(
            status_code=409,
            detail="Candidate already has this skill",
        ) from None


@router.patch(
    "/{candidate_id}/skills/{association_id}",
    response_model=CandidateSkillResponse,
)
def update_candidate_skill(
    candidate_id: uuid.UUID,
    association_id: uuid.UUID,
    data: CandidateSkillUpdate,
    db: Session = Depends(get_db),
) -> CandidateSkillResponse:
    try:
        candidate_skill = CandidateService(db).update_skill(
            candidate_id,
            association_id,
            data,
        )
        return CandidateSkillResponse.model_validate(candidate_skill)

    except CandidateSkillNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate skill not found",
        ) from None


@router.delete(
    "/{candidate_id}/skills/{association_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_candidate_skill(
    candidate_id: uuid.UUID,
    association_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> None:
    try:
        CandidateService(db).remove_skill(
            candidate_id,
            association_id,
        )

    except CandidateSkillNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate skill not found",
        ) from None


@router.get(
    "/{candidate_id}/recommendations",
    response_model=CandidateJobRecommendationResponse,
)
def get_candidate_recommendations(
    candidate_id: uuid.UUID,
    location: str | None = None,
    employment_type: str | None = None,
    min_match: float = Query(default=0, ge=0, le=100),
    sort_by: Literal[
        "relevance",
        "match_desc",
        "match_asc",
        "date_desc",
        "date_asc",
    ] = "relevance",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> CandidateJobRecommendationResponse:
    candidate_service = CandidateService(db)
    recommendation_service = JobRecommendationService(db)
    try:
        candidate = candidate_service.get_candidate(candidate_id)

        if not candidate.skills:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    "Candidate has no skills. "
                    "Add skills before requesting recommendations."
                ),
            )

        candidate_skills = candidate.skills

        return recommendation_service.recommend_for_candidate(
            candidate_id=candidate_id,
            candidate_skills=candidate_skills,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
            sort_by=sort_by,
            page=page,
            page_size=page_size,
        )
    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None


@router.get(
    "/{candidate_id}/skill-gaps",
    response_model=CandidateSkillGapResponse,
)
def get_candidate_skill_gaps(
    candidate_id: uuid.UUID,
    location: str | None = None,
    employment_type: str | None = None,
    min_match: float = Query(default=0, ge=0, le=100),
    db: Session = Depends(get_db),
) -> CandidateSkillGapResponse:
    candidate_service = CandidateService(db)
    recommendation_service = JobRecommendationService(db)

    try:
        candidate = candidate_service.get_candidate(candidate_id)

        if not candidate.skills:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Candidate has no skills. "
                    "Add skills before requesting skill gap analysis."
                ),
            )

        return recommendation_service.analyze_candidate_skill_gaps(
            candidate_id=candidate_id,
            candidate_skills=candidate.skills,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
        )

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None


@router.get(
    "/{candidate_id}/recommendations/{job_id}/explanation",
    response_model=RecommendationExplanationResponse,
)
def get_candidate_job_explanation(
    candidate_id: uuid.UUID,
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> RecommendationExplanationResponse:
    candidate_service = CandidateService(db)
    recommendation_service = JobRecommendationService(db)

    try:
        candidate = candidate_service.get_candidate(candidate_id)

        if not candidate.skills:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Candidate has no skills. "
                    "Add skills before requesting explanations."
                ),
            )

        explanation = recommendation_service.explain_candidate_job(
            candidate_id=candidate_id,
            candidate_skills=candidate.skills,
            job_id=job_id,
        )

        if explanation is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found or has no required skills.",
            )

        return explanation

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None


@router.get(
    "/{candidate_id}/recommendations/evaluation",
    response_model=RecommendationEvaluationResponse,
)
def evaluate_candidate_recommendations(
    candidate_id: uuid.UUID,
    k: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> RecommendationEvaluationResponse:
    try:
        return RecommendationEvaluationService(db).evaluate(
            candidate_id=candidate_id,
            k=k,
        )

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None


@router.put(
    "/{candidate_id}/feedback/{job_id}",
    response_model=RecommendationFeedbackResponse,
)
def set_recommendation_feedback(
    candidate_id: uuid.UUID,
    job_id: uuid.UUID,
    data: RecommendationFeedbackCreate,
    db: Session = Depends(get_db),
) -> RecommendationFeedbackResponse:
    try:
        feedback = RecommendationFeedbackService(db).set_feedback(
            candidate_id,
            job_id,
            data,
        )
        return RecommendationFeedbackResponse.model_validate(feedback)

    except FeedbackCandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except FeedbackJobNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        ) from None

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


@router.get(
    "/{candidate_id}/feedback",
    response_model=RecommendationFeedbackListResponse,
)
def get_recommendation_feedback(
    candidate_id: uuid.UUID,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> RecommendationFeedbackListResponse:
    try:
        items, total = RecommendationFeedbackService(db).get_feedback(
            candidate_id,
            page,
            page_size,
        )

        return RecommendationFeedbackListResponse(
            items=[
                RecommendationFeedbackResponse.model_validate(item) for item in items
            ],
            total=total,
            page=page,
            page_size=page_size,
        )

    except FeedbackCandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None


@router.delete(
    "/{candidate_id}/feedback/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_recommendation_feedback(
    candidate_id: uuid.UUID,
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> None:
    try:
        RecommendationFeedbackService(db).delete_feedback(
            candidate_id,
            job_id,
        )

    except FeedbackCandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except RecommendationFeedbackNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Feedback not found",
        ) from None


@router.post(
    "/{candidate_id}/learning-roadmap/generate",
    response_model=LearningRoadmapResponse,
)
def generate_candidate_learning_roadmap(
    candidate_id: uuid.UUID,
    location: str | None = None,
    employment_type: str | None = None,
    min_match: float = Query(default=0, ge=0, le=100),
    db: Session = Depends(get_db),
) -> LearningRoadmapResponse:
    try:
        return LearningRoadmapService(db).generate_roadmap(
            candidate_id=candidate_id,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
        )

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None


@router.get(
    "/{candidate_id}/learning-roadmap",
    response_model=LearningRoadmapResponse,
)
def get_candidate_learning_roadmap(
    candidate_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> LearningRoadmapResponse:
    try:
        return LearningRoadmapService(db).get_roadmap(candidate_id)

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None


@router.patch(
    "/{candidate_id}/learning-roadmap/{goal_id}",
    response_model=LearningGoalResponse,
)
def update_candidate_learning_goal(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    data: LearningGoalUpdate,
    db: Session = Depends(get_db),
) -> LearningGoalResponse:
    try:
        return LearningRoadmapService(db).update_goal_status(
            candidate_id=candidate_id,
            goal_id=goal_id,
            status=data.status,
        )

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except LearningGoalNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Learning goal not found",
        ) from None

    except LearningGoalIncompleteMilestonesError:
        raise HTTPException(
            status_code=422,
            detail="Complete all learning milestones before completing this goal.",
        ) from None


@router.post(
    "/{candidate_id}/learning-roadmap/{goal_id}/milestones",
    response_model=LearningMilestoneResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_learning_milestone(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    payload: LearningMilestoneCreate,
    db: Session = Depends(get_db),
) -> LearningMilestoneResponse:
    return LearningMilestoneService(db).create_milestone(
        candidate_id=candidate_id,
        goal_id=goal_id,
        payload=payload,
    )


@router.get(
    "/{candidate_id}/learning-roadmap/{goal_id}/milestones",
    response_model=list[LearningMilestoneResponse],
)
def get_learning_milestones(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> list[LearningMilestoneResponse]:
    return LearningMilestoneService(db).get_milestones(
        candidate_id=candidate_id,
        goal_id=goal_id,
    )


@router.patch(
    "/{candidate_id}/learning-roadmap/{goal_id}/milestones/{milestone_id}",
    response_model=LearningMilestoneResponse,
)
def update_learning_milestone(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    milestone_id: uuid.UUID,
    payload: LearningMilestoneUpdate,
    db: Session = Depends(get_db),
) -> LearningMilestoneResponse:
    return LearningMilestoneService(db).update_milestone_status(
        candidate_id=candidate_id,
        goal_id=goal_id,
        milestone_id=milestone_id,
        new_status=payload.status,
    )


@router.get(
    "/{candidate_id}/learning-roadmap/{goal_id}/resources",
    response_model=LearningResourceRecommendationResponse,
)
def get_learning_resource_recommendations(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> LearningResourceRecommendationResponse:
    service = LearningResourceService(db)
    return service.recommend_for_goal(candidate_id, goal_id)


@router.put(
    "/{candidate_id}/learning-roadmap/{goal_id}/resources/{resource_id}",
    response_model=LearningResourceProgressResponse,
)
def update_learning_resource_progress(
    candidate_id: uuid.UUID,
    goal_id: uuid.UUID,
    resource_id: uuid.UUID,
    payload: LearningResourceProgressUpdate,
    db: Session = Depends(get_db),
) -> LearningResourceProgressResponse:
    service = LearningResourceService(db)
    return service.update_progress(
        candidate_id=candidate_id,
        goal_id=goal_id,
        resource_id=resource_id,
        new_status=payload.status,
    )


@router.get(
    "/{candidate_id}/learning-progress",
    response_model=LearningProgressResponse,
)
def get_candidate_learning_progress(
    candidate_id: UUID,
    db: Session = Depends(get_db),
) -> LearningProgressResponse:
    service = LearningProgressService(db)
    return service.get_candidate_progress(candidate_id)


@router.get(
    "/{candidate_id}/next-skill-recommendations",
    response_model=NextSkillRecommendationResponse,
)
def get_next_skill_recommendations(
    candidate_id: uuid.UUID,
    location: str | None = None,
    employment_type: str | None = None,
    min_match: float = Query(default=0, ge=0, le=100),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
) -> NextSkillRecommendationResponse:
    try:
        return NextSkillRecommendationService(db).recommend_next_skills(
            candidate_id=candidate_id,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
            limit=limit,
        )

    except CandidateNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        ) from None

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail="Candidate has no recognized skills",
        ) from None
