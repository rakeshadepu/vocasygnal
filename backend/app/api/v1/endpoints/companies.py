import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.company import CompanyCreate, CompanyResponse
from app.services.company_service import CompanyService

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.post(
    "",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_company(
    data: CompanyCreate,
    db: Session = Depends(get_db),
) -> CompanyResponse:
    company = CompanyService(db).create_company(data)
    return CompanyResponse.model_validate(company)


@router.get(
    "",
    response_model=list[CompanyResponse],
)
def list_companies(
    db: Session = Depends(get_db),
) -> list[CompanyResponse]:
    companies = CompanyService(db).list_companies()

    return [CompanyResponse.model_validate(company) for company in companies]


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
)
def get_company(
    company_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CompanyResponse:
    company = CompanyService(db).get_company(company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found",
        )

    return CompanyResponse.model_validate(company)
