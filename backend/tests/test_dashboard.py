from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job


def create_company(client, name: str) -> str:
    response = client.post(
        "/api/v1/companies",
        json={
            "name": name,
            "website": "https://example.com",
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
) -> str:
    response = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": "Software Developer",
            "description": description,
            "location": location,
            "employment_type": employment_type,
            "source": "dashboard_test",
            "external_id": external_id,
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def set_job_created_at(
    db_session: Session,
    job_id: str,
    created_at: datetime,
) -> None:
    job = db_session.scalar(select(Job).where(Job.id == job_id))
    assert job is not None

    job.created_at = created_at
    db_session.flush()


def test_dashboard_returns_overview_and_analytics(
    client,
    db_session: Session,
):
    company_one = create_company(client, "Dashboard Company One")
    company_two = create_company(client, "Dashboard Company Two")

    job_one = create_job(
        client,
        company_one,
        "dashboard-001",
        "Develop backend applications using Python, FastAPI and Docker.",
        "Berlin",
        "Working Student",
    )

    job_two = create_job(
        client,
        company_one,
        "dashboard-002",
        "Build data pipelines using Python and PostgreSQL.",
        "Berlin",
        "Full-time",
    )

    job_three = create_job(
        client,
        company_two,
        "dashboard-003",
        "Develop frontend applications using React and TypeScript.",
        "Potsdam",
        "Part-time",
    )

    now = datetime.now(UTC)

    set_job_created_at(db_session, job_one, now - timedelta(days=3))
    set_job_created_at(db_session, job_two, now - timedelta(days=15))
    set_job_created_at(db_session, job_three, now - timedelta(days=45))

    response = client.get("/api/v1/analytics/dashboard")

    assert response.status_code == 200

    data = response.json()

    assert data["overview"]["total_jobs"] == 3
    assert data["overview"]["total_companies"] == 2
    assert data["overview"]["total_skills"] >= 5

    assert data["job_activity"]["last_7_days"] == 1
    assert data["job_activity"]["last_30_days"] == 2

    skills = {item["skill_name"]: item for item in data["top_skills"]}

    assert skills["Python"]["job_count"] == 2
    assert skills["FastAPI"]["job_count"] == 1

    locations = {item["location"]: item["job_count"] for item in data["top_locations"]}

    assert locations["Berlin"] == 2
    assert locations["Potsdam"] == 1

    employment_types = {
        item["employment_type"]: item["job_count"] for item in data["employment_types"]
    }

    assert employment_types["Working Student"] == 1
    assert employment_types["Full-time"] == 1
    assert employment_types["Part-time"] == 1


def test_dashboard_applies_location_filter(client):
    company_id = create_company(client, "Dashboard Filter Company")

    create_job(
        client,
        company_id,
        "dashboard-filter-001",
        "Develop applications using Python and FastAPI.",
        "Berlin",
        "Working Student",
    )

    create_job(
        client,
        company_id,
        "dashboard-filter-002",
        "Develop applications using React and TypeScript.",
        "Potsdam",
        "Full-time",
    )

    response = client.get(
        "/api/v1/analytics/dashboard",
        params={"location": "Berlin"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["overview"]["total_jobs"] == 1
    assert data["overview"]["total_companies"] == 1

    assert data["top_locations"] == [{"location": "Berlin", "job_count": 1}]

    assert data["employment_types"] == [
        {"employment_type": "Working Student", "job_count": 1}
    ]


def test_dashboard_applies_employment_type_filter(client):
    company_id = create_company(client, "Dashboard Employment Company")

    create_job(
        client,
        company_id,
        "dashboard-employment-001",
        "Develop backend applications using Python.",
        "Berlin",
        "Working Student",
    )

    create_job(
        client,
        company_id,
        "dashboard-employment-002",
        "Develop frontend applications using React.",
        "Potsdam",
        "Full-time",
    )

    response = client.get(
        "/api/v1/analytics/dashboard",
        params={"employment_type": "Full-time"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["overview"]["total_jobs"] == 1
    assert data["top_locations"] == [{"location": "Potsdam", "job_count": 1}]


def test_dashboard_applies_date_range_filter(
    client,
    db_session: Session,
):
    company_id = create_company(client, "Dashboard Date Company")

    first_job = create_job(
        client,
        company_id,
        "dashboard-date-001",
        "Develop applications using Python.",
    )

    second_job = create_job(
        client,
        company_id,
        "dashboard-date-002",
        "Develop applications using React.",
    )

    now = datetime.now(UTC)

    set_job_created_at(db_session, first_job, now - timedelta(days=5))
    set_job_created_at(db_session, second_job, now - timedelta(days=20))

    start_date = (now - timedelta(days=10)).isoformat()
    end_date = (now - timedelta(days=1)).isoformat()

    response = client.get(
        "/api/v1/analytics/dashboard",
        params={
            "start_date": start_date,
            "end_date": end_date,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["overview"]["total_jobs"] == 1
    assert data["job_activity"]["last_7_days"] == 1
    assert data["job_activity"]["last_30_days"] == 1


def test_dashboard_rejects_invalid_date_range(client):
    response = client.get(
        "/api/v1/analytics/dashboard",
        params={
            "start_date": "2026-12-03T00:00:00+00:00",
            "end_date": "2026-12-01T00:00:00+00:00",
        },
    )

    assert response.status_code == 422


def test_dashboard_returns_empty_results(client):
    response = client.get("/api/v1/analytics/dashboard")

    assert response.status_code == 200

    data = response.json()

    assert data["overview"] == {
        "total_jobs": 0,
        "total_companies": 0,
        "total_skills": 0,
    }

    assert data["job_activity"] == {
        "last_7_days": 0,
        "last_30_days": 0,
    }

    assert data["top_skills"] == []
    assert data["top_locations"] == []
    assert data["employment_types"] == []
