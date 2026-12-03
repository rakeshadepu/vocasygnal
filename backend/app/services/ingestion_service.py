from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ingestion.csv_parser import parse_csv_content
from app.ingestion.validators import validate_csv_row
from app.repositories.company_repository import CompanyRepository
from app.repositories.job_repository import JobRepository
from app.schemas.company import CompanyCreate
from app.schemas.ingestion import (
    IngestionResponse,
    IngestionRowError,
)
from app.schemas.job import JobCreate
from app.services.skill_service import SkillService


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.company_repository = CompanyRepository(db)
        self.job_repository = JobRepository(db)

    def ingest_csv(self, content: str) -> IngestionResponse:
        rows = parse_csv_content(content)

        imported = 0
        duplicates = 0
        rejected = 0
        errors: list[IngestionRowError] = []

        for row in rows:
            record, validation_error = validate_csv_row(row)

            if record is None:
                rejected += 1
                errors.append(
                    IngestionRowError(
                        row_number=row.row_number,
                        reason=validation_error or "Invalid CSV row.",
                    )
                )
                continue

            try:
                is_duplicate = False

                with self.db.begin_nested():
                    existing_job = self.job_repository.get_by_source_id(
                        record.source,
                        record.external_id,
                    )

                    if existing_job is not None:
                        is_duplicate = True
                    else:
                        company = self.company_repository.get_by_name(
                            record.company_name
                        )

                        if company is None:
                            company = self.company_repository.create(
                                CompanyCreate(
                                    name=record.company_name,
                                    website=record.company_website,
                                    industry=record.company_industry,
                                )
                            )

                        job_data = JobCreate(
                            company_id=company.id,
                            title=record.title,
                            description=record.description,
                            location=record.location,
                            employment_type=record.employment_type,
                            source=record.source,
                            external_id=record.external_id,
                            source_url=record.source_url,
                            posted_at=record.posted_at,
                        )

                        job = self.job_repository.create(job_data)
                        SkillService(self.db).extract_and_attach(job)

                if is_duplicate:
                    duplicates += 1
                else:
                    imported += 1

            except IntegrityError:
                # The savepoint has been rolled back. Check whether another
                # transaction inserted the same job in the meantime.
                existing_job = self.job_repository.get_by_source_id(
                    record.source,
                    record.external_id,
                )

                if existing_job is not None:
                    duplicates += 1
                else:
                    rejected += 1
                    errors.append(
                        IngestionRowError(
                            row_number=row.row_number,
                            reason=(
                                "Database constraint violation "
                                "while importing this row."
                            ),
                        )
                    )

        self.db.commit()

        return IngestionResponse(
            total_rows=len(rows),
            imported=imported,
            duplicates=duplicates,
            rejected=rejected,
            errors=errors,
        )
