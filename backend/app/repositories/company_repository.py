import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.schemas.company import CompanyCreate


class CompanyRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: CompanyCreate) -> Company:
        company = Company(
            name=data.name,
            website=str(data.website) if data.website else None,
            industry=data.industry,
        )

        self.db.add(company)
        self.db.flush()

        return company

    def get_by_id(self, company_id: uuid.UUID) -> Company | None:
        return self.db.get(Company, company_id)

    def get_all(self, limit: int = 50) -> list[Company]:
        statement = select(Company).order_by(Company.name.asc()).limit(limit)

        return list(self.db.scalars(statement).all())

    def get_by_name(self, name: str) -> Company | None:
        statement = (
            select(Company)
            .where(func.lower(Company.name) == name.strip().lower())
            .order_by(Company.created_at.asc())
            .limit(1)
        )

        return self.db.scalar(statement)
