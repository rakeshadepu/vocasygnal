from fastapi import APIRouter

from app.api.v1.endpoints import (
    analytics,
    candidates,
    companies,
    health,
    ingestion,
    jobs,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(companies.router)
api_router.include_router(jobs.router)
api_router.include_router(ingestion.router)
api_router.include_router(analytics.router)
api_router.include_router(candidates.router)
