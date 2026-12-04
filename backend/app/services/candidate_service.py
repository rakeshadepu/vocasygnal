import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.candidate_skill import CandidateSkill
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.skill_repository import SkillRepository
from app.schemas.candidate import (
    CandidateCreate,
    CandidateSkillCreate,
    CandidateSkillUpdate,
    CandidateUpdate,
)
from app.skills.catalog import SKILL_CATALOG


class CandidateNotFoundError(Exception):
    pass


class CandidateAlreadyExistsError(Exception):
    pass


class CandidateSkillNotFoundError(Exception):
    pass


class UnsupportedSkillError(Exception):
    pass


class DuplicateCandidateSkillError(Exception):
    pass


class CandidateService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateRepository(db)
        self.skills = SkillRepository(db)

    @staticmethod
    def normalize_skill(skill_name: str) -> str:
        requested = skill_name.strip().casefold()

        for canonical_name, metadata in SKILL_CATALOG.items():
            aliases = metadata.get("aliases", [])

            if not isinstance(aliases, list):
                continue

            accepted_names = [canonical_name, *aliases]

            if any(
                isinstance(alias, str) and alias.casefold() == requested
                for alias in accepted_names
            ):
                return canonical_name

        raise UnsupportedSkillError()

    def create_candidate(self, data: CandidateCreate) -> Candidate:
        if self.candidates.get_by_email(data.email):
            raise CandidateAlreadyExistsError()

        try:
            candidate = self.candidates.create(data.model_dump())
            self.db.commit()
            return self.candidates.get_by_id(candidate.id) or candidate
        except IntegrityError as exc:
            self.db.rollback()
            raise CandidateAlreadyExistsError() from exc

    def get_candidate(self, candidate_id: uuid.UUID) -> Candidate:
        candidate = self.candidates.get_by_id(candidate_id)

        if candidate is None:
            raise CandidateNotFoundError()

        return candidate

    def list_candidates(self) -> list[Candidate]:
        return self.candidates.list_all()

    def update_candidate(
        self,
        candidate_id: uuid.UUID,
        data: CandidateUpdate,
    ) -> Candidate:
        candidate = self.get_candidate(candidate_id)
        updates = data.model_dump(exclude_unset=True)

        if "email" in updates:
            email = updates["email"]

            if not isinstance(email, str):
                raise ValueError("Email cannot be null")

            existing = self.candidates.get_by_email(email)

            if existing and existing.id != candidate_id:
                raise CandidateAlreadyExistsError()

        try:
            self.candidates.update(candidate, updates)
            self.db.commit()
            return self.get_candidate(candidate_id)
        except IntegrityError as exc:
            self.db.rollback()
            raise CandidateAlreadyExistsError() from exc

    def delete_candidate(self, candidate_id: uuid.UUID) -> None:
        candidate = self.get_candidate(candidate_id)
        self.candidates.delete(candidate)
        self.db.commit()

    def add_skill(
        self,
        candidate_id: uuid.UUID,
        data: CandidateSkillCreate,
    ) -> CandidateSkill:
        self.get_candidate(candidate_id)

        canonical_name = self.normalize_skill(data.skill_name)
        normalized_name = canonical_name.casefold()

        skill = self.skills.get_by_normalized_name(normalized_name)

        if skill is None:
            metadata = SKILL_CATALOG[canonical_name]
            category = metadata.get("category")

            skill = self.skills.create(
                name=canonical_name,
                category=category if isinstance(category, str) else None,
            )

        existing = self.candidates.get_candidate_skill(
            candidate_id,
            skill.id,
        )

        if existing:
            raise DuplicateCandidateSkillError()

        try:
            candidate_skill = self.candidates.add_skill(
                candidate_id=candidate_id,
                skill_id=skill.id,
                proficiency=data.proficiency,
                years_experience=data.years_experience,
            )
            self.db.commit()

            result = self.candidates.get_skill_by_association_id(
                candidate_id,
                candidate_skill.id,
            )

            return result or candidate_skill

        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateCandidateSkillError() from exc

    def update_skill(
        self,
        candidate_id: uuid.UUID,
        association_id: uuid.UUID,
        data: CandidateSkillUpdate,
    ) -> CandidateSkill:
        candidate_skill = self.candidates.get_skill_by_association_id(
            candidate_id,
            association_id,
        )

        if candidate_skill is None:
            raise CandidateSkillNotFoundError()

        updates = data.model_dump(exclude_unset=True)

        for field, value in updates.items():
            setattr(candidate_skill, field, value)

        self.db.commit()

        result = self.candidates.get_skill_by_association_id(
            candidate_id,
            association_id,
        )

        return result or candidate_skill

    def remove_skill(
        self,
        candidate_id: uuid.UUID,
        association_id: uuid.UUID,
    ) -> None:
        candidate_skill = self.candidates.get_skill_by_association_id(
            candidate_id,
            association_id,
        )

        if candidate_skill is None:
            raise CandidateSkillNotFoundError()

        self.candidates.delete_skill(candidate_skill)
        self.db.commit()
