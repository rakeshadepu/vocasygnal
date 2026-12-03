import uuid

from sqlalchemy.orm import Session

from app.models.company import Company
from app.repositories.company_repository import CompanyRepository
from app.schemas.company import CompanyCreate


class CompanyService:
    def __init__(self, db: Session) -> None:
        self.repository = CompanyRepository(db)
        self.db = db

    def create_company(self, data: CompanyCreate) -> Company:
        company = self.repository.create(data)
        self.db.commit()
        self.db.refresh(company)

        return company

    def get_company(self, company_id: uuid.UUID) -> Company | None:
        return self.repository.get_by_id(company_id)

    def list_companies(self) -> list[Company]:
        return self.repository.get_all()
