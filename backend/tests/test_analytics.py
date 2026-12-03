from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job_skill import JobSkill
from app.models.skill import Skill


def create_company(client) -> str:
    response = client.post(
        "/api/v1/companies",
        json={
            "name": "Analytics Test GmbH",
            "website": "https://analytics-example.com",
            "industry": "Technology",
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def create_job(
    client,
    company_id: str,
    external_id: str,
    description: str,
    location: str = "Berlin",
    employment_type: str = "Working Student",
):
    return client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": "Software Developer",
            "description": description,
            "location": location,
            "employment_type": employment_type,
            "source": "analytics_test",
            "external_id": external_id,
        },
    )


def create_test_jobs(client) -> None:
    company_id = create_company(client)

    first = create_job(
        client,
        company_id,
        "analytics-001",
        "Develop backend applications using Python, FastAPI and Docker.",
        location="Berlin",
    )

    second = create_job(
        client,
        company_id,
        "analytics-002",
        "Build data pipelines using Python and PostgreSQL.",
        location="Potsdam",
    )

    assert first.status_code == 201
    assert second.status_code == 201


def test_skill_demand_returns_aggregated_counts(client):
    create_test_jobs(client)

    response = client.get("/api/v1/analytics/skills")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 4
    assert data["page"] == 1
    assert data["page_size"] == 20

    skills = {item["skill_name"]: item for item in data["items"]}

    assert skills["Python"]["job_count"] == 2
    assert skills["FastAPI"]["job_count"] == 1
    assert skills["Docker"]["job_count"] == 1
    assert skills["PostgreSQL"]["job_count"] == 1


def test_skill_demand_supports_pagination(client):
    create_test_jobs(client)

    response = client.get(
        "/api/v1/analytics/skills",
        params={
            "page": 1,
            "page_size": 1,
            "sort_by": "name",
            "descending": False,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["total"] >= 4
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert data["total_pages"] == data["total"]


def test_skill_demand_filters_by_location(client):
    create_test_jobs(client)

    response = client.get(
        "/api/v1/analytics/skills",
        params={"location": "Berlin"},
    )

    assert response.status_code == 200

    skills = {item["skill_name"]: item for item in response.json()["items"]}

    assert skills["Python"]["job_count"] == 1
    assert skills["FastAPI"]["job_count"] == 1
    assert skills["Docker"]["job_count"] == 1
    assert "PostgreSQL" not in skills


def test_skill_demand_filters_by_employment_type(client):
    company_id = create_company(client)

    working_student = create_job(
        client,
        company_id,
        "analytics-003",
        "Develop applications using Python and FastAPI.",
        employment_type="Working Student",
    )

    full_time = create_job(
        client,
        company_id,
        "analytics-004",
        "Build applications using Python and Docker.",
        employment_type="Full-time",
    )

    assert working_student.status_code == 201
    assert full_time.status_code == 201

    response = client.get(
        "/api/v1/analytics/skills",
        params={"employment_type": "Working Student"},
    )

    assert response.status_code == 200

    skills = {item["skill_name"]: item for item in response.json()["items"]}

    assert skills["Python"]["job_count"] == 1
    assert skills["FastAPI"]["job_count"] == 1
    assert "Docker" not in skills


def test_category_demand_returns_aggregated_categories(client):
    create_test_jobs(client)

    response = client.get("/api/v1/analytics/skills/categories")

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0
    assert all(item["category"] for item in items)
    assert all(item["skill_count"] > 0 for item in items)
    assert all(item["job_count"] > 0 for item in items)


def test_skill_statistics_returns_correct_data(client, db_session: Session):
    create_test_jobs(client)

    response = client.get("/api/v1/analytics/skills/Python")

    assert response.status_code == 200

    data = response.json()

    python_skill = db_session.scalar(
        select(Skill).where(Skill.normalized_name == "python")
    )

    assert python_skill is not None
    assert data["skill_id"] == str(python_skill.id)
    assert data["skill_name"] == "Python"
    assert data["job_count"] == 2
    assert data["first_seen_at"] is not None


def test_skill_statistics_returns_404_for_unknown_skill(client):
    response = client.get("/api/v1/analytics/skills/NonexistentSkillXYZ")

    assert response.status_code == 404


def test_analytics_counts_distinct_jobs(client, db_session: Session):
    create_test_jobs(client)

    response = client.get("/api/v1/analytics/skills")

    assert response.status_code == 200

    python_skill = db_session.scalar(
        select(Skill).where(Skill.normalized_name == "python")
    )

    assert python_skill is not None

    associations = list(
        db_session.scalars(
            select(JobSkill).where(JobSkill.skill_id == python_skill.id)
        ).all()
    )

    assert len(associations) == 2

    python_result = next(
        item for item in response.json()["items"] if item["skill_name"] == "Python"
    )

    assert python_result["job_count"] == 2
