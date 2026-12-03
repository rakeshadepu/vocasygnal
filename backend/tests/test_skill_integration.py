from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_skill import JobSkill
from app.models.skill import Skill
from app.services.skill_service import SkillService


def create_company(client) -> str:
    response = client.post(
        "/api/v1/companies",
        json={
            "name": "Skill Test GmbH",
            "website": "https://example.com",
            "industry": "Technology",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def create_job(client, company_id: str, external_id: str, description: str):
    return client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": "Software Developer",
            "description": description,
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "skill_test",
            "external_id": external_id,
        },
    )


def test_manual_job_creation_persists_skills(client, db_session: Session):
    company_id = create_company(client)

    response = create_job(
        client,
        company_id,
        "skill-001",
        "Develop backend applications using Python, FastAPI and Docker.",
    )

    assert response.status_code == 201

    skills = list(db_session.scalars(select(Skill).order_by(Skill.name)).all())

    assert {skill.name for skill in skills} == {
        "Docker",
        "FastAPI",
        "Python",
    }

    job = db_session.scalar(select(Job).where(Job.external_id == "skill-001"))
    assert job is not None

    associations = list(
        db_session.scalars(select(JobSkill).where(JobSkill.job_id == job.id)).all()
    )

    assert len(associations) == 3
    assert all(item.confidence == 1.0 for item in associations)
    assert all(item.extraction_method == "dictionary" for item in associations)


def test_skill_alias_is_normalized(client, db_session: Session):
    company_id = create_company(client)

    response = create_job(
        client,
        company_id,
        "skill-002",
        "Experience with Postgres is required for backend development.",
    )

    assert response.status_code == 201

    skill = db_session.scalar(
        select(Skill).where(Skill.normalized_name == "postgresql")
    )

    assert skill is not None
    assert skill.name == "PostgreSQL"


def test_multiple_jobs_share_one_skill_record(
    client,
    db_session: Session,
):
    company_id = create_company(client)

    first = create_job(
        client,
        company_id,
        "skill-003",
        "Develop applications using Python and FastAPI.",
    )

    second = create_job(
        client,
        company_id,
        "skill-004",
        "Build data pipelines using Python and PostgreSQL.",
    )

    assert first.status_code == 201
    assert second.status_code == 201

    python_count = db_session.scalar(
        select(func.count()).select_from(Skill).where(Skill.normalized_name == "python")
    )

    assert python_count == 1

    python_skill = db_session.scalar(
        select(Skill).where(Skill.normalized_name == "python")
    )
    assert python_skill is not None

    association_count = db_session.scalar(
        select(func.count())
        .select_from(JobSkill)
        .where(JobSkill.skill_id == python_skill.id)
    )

    assert association_count == 2


def test_repeated_extraction_does_not_create_duplicates(
    client,
    db_session: Session,
):
    company_id = create_company(client)

    response = create_job(
        client,
        company_id,
        "skill-005",
        "Develop applications using Python and Docker.",
    )

    assert response.status_code == 201

    job = db_session.scalar(select(Job).where(Job.external_id == "skill-005"))
    assert job is not None

    service = SkillService(db_session)

    first_result = service.extract_and_attach(job)
    second_result = service.extract_and_attach(job)

    assert first_result == second_result

    association_count = db_session.scalar(
        select(func.count()).select_from(JobSkill).where(JobSkill.job_id == job.id)
    )

    assert association_count == 2


def test_csv_ingestion_persists_skills(client, db_session: Session):
    content = (
        "company_name,title,description,source,external_id\n"
        "CSV Skill GmbH,Data Engineer,"
        '"Build data pipelines using Python, PostgreSQL and Docker",'
        "csv_skill_test,skill-006\n"
    )
    response = client.post(
        "/api/v1/ingestion/csv",
        files={
            "file": (
                "skills.csv",
                content.encode("utf-8"),
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["imported"] == 1

    job = db_session.scalar(select(Job).where(Job.external_id == "skill-006"))
    assert job is not None

    associated_names = set(
        db_session.scalars(
            select(Skill.name)
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .where(JobSkill.job_id == job.id)
        ).all()
    )

    assert associated_names == {
        "Python",
        "PostgreSQL",
        "Docker",
    }
