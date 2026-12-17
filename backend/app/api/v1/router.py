from fastapi import APIRouter

from app.api.v1.endpoints import (
    analytics,
    application_insights,
    applications,
    candidates,
    companies,
    health,
    ingestion,
    interview_assessments,
    jobs,
    learning_resources,
    skills,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(companies.router)
api_router.include_router(jobs.router)
api_router.include_router(ingestion.router)
api_router.include_router(analytics.router)
api_router.include_router(candidates.router)
api_router.include_router(learning_resources.router)
api_router.include_router(skills.router)
api_router.include_router(applications.router)
api_router.include_router(application_insights.router)
api_router.include_router(interview_assessments.router)
