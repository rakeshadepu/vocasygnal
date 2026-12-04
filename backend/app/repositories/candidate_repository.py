import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.candidate import Candidate
from app.models.candidate_skill import CandidateSkill


class CandidateRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: dict[str, object]) -> Candidate:
        candidate = Candidate(**data)
        self.db.add(candidate)
        self.db.flush()
        return candidate

    def get_by_id(self, candidate_id: uuid.UUID) -> Candidate | None:
        statement = (
            select(Candidate)
            .options(selectinload(Candidate.skills).selectinload(CandidateSkill.skill))
            .where(Candidate.id == candidate_id)
        )
        return self.db.scalar(statement)

    def get_by_email(self, email: str) -> Candidate | None:
        statement = select(Candidate).where(
            func.lower(Candidate.email) == email.lower()
        )
        return self.db.scalar(statement)

    def list_all(self) -> list[Candidate]:
        statement = (
            select(Candidate)
            .options(selectinload(Candidate.skills).selectinload(CandidateSkill.skill))
            .order_by(Candidate.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def update(
        self,
        candidate: Candidate,
        data: dict[str, object],
    ) -> Candidate:
        for field, value in data.items():
            setattr(candidate, field, value)

        self.db.flush()
        return candidate

    def delete(self, candidate: Candidate) -> None:
        self.db.delete(candidate)

    def get_candidate_skill(
        self,
        candidate_id: uuid.UUID,
        skill_id: uuid.UUID,
    ) -> CandidateSkill | None:
        statement = select(CandidateSkill).where(
            CandidateSkill.candidate_id == candidate_id,
            CandidateSkill.skill_id == skill_id,
        )
        return self.db.scalar(statement)

    def add_skill(
        self,
        candidate_id: uuid.UUID,
        skill_id: uuid.UUID,
        proficiency: str,
        years_experience: float | None,
    ) -> CandidateSkill:
        candidate_skill = CandidateSkill(
            candidate_id=candidate_id,
            skill_id=skill_id,
            proficiency=proficiency,
            years_experience=years_experience,
        )
        self.db.add(candidate_skill)
        self.db.flush()
        return candidate_skill

    def get_skill_by_association_id(
        self,
        candidate_id: uuid.UUID,
        association_id: uuid.UUID,
    ) -> CandidateSkill | None:
        statement = (
            select(CandidateSkill)
            .options(selectinload(CandidateSkill.skill))
            .where(
                CandidateSkill.candidate_id == candidate_id,
                CandidateSkill.id == association_id,
            )
        )
        return self.db.scalar(statement)

    def delete_skill(self, candidate_skill: CandidateSkill) -> None:
        self.db.delete(candidate_skill)
