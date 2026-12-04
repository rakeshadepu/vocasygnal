from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job


def create_company(client) -> str:
    response = client.post(
        "/api/v1/companies",
        json={
            "name": "Insights Test GmbH",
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
            "source": "insights_test",
            "external_id": external_id,
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def set_created_at(
    db_session: Session,
    job_id: str,
    created_at: datetime,
) -> None:
    job = db_session.scalar(select(Job).where(Job.id == job_id))
    assert job is not None

    job.created_at = created_at
    db_session.flush()


def test_market_insights_detect_growing_skill(
    client,
    db_session: Session,
):
    company_id = create_company(client)
    now = datetime.now(UTC)

    for index in range(3):
        job_id = create_job(
            client,
            company_id,
            f"insights-current-{index}",
            "Develop backend applications using Python and FastAPI.",
        )

        set_created_at(
            db_session,
            job_id,
            now - timedelta(days=5 + index),
        )

    previous_job = create_job(
        client,
        company_id,
        "insights-previous",
        "Develop backend applications using Python and FastAPI.",
    )

    set_created_at(
        db_session,
        previous_job,
        now - timedelta(days=40),
    )

    response = client.get(
        "/api/v1/analytics/insights",
        params={"period_days": 30},
    )

    assert response.status_code == 200

    data = response.json()

    python_insights = [
        item
        for item in data["insights"]
        if item["category"] == "skill" and item["title"] == "Growing demand for Python"
    ]

    assert len(python_insights) == 1

    insight = python_insights[0]

    assert insight["direction"] == "up"
    assert insight["current_value"] == 3
    assert insight["previous_value"] == 1
    assert insight["change_percent"] == 200.0


def test_market_insights_include_location_and_employment(
    client,
):
    company_id = create_company(client)

    create_job(
        client,
        company_id,
        "insights-location-001",
        "Develop applications using Python.",
        "Berlin",
        "Working Student",
    )

    create_job(
        client,
        company_id,
        "insights-location-002",
        "Develop applications using Python.",
        "Berlin",
        "Working Student",
    )

    response = client.get(
        "/api/v1/analytics/insights",
        params={"period_days": 30},
    )

    assert response.status_code == 200

    insights = response.json()["insights"]

    assert any(
        item["category"] == "location" and "Berlin" in item["title"]
        for item in insights
    )

    assert any(
        item["category"] == "employment_type" and "Working Student" in item["title"]
        for item in insights
    )


def test_market_insights_apply_location_filter(client):
    company_id = create_company(client)

    create_job(
        client,
        company_id,
        "insights-filter-001",
        "Develop applications using Python.",
        "Berlin",
    )

    create_job(
        client,
        company_id,
        "insights-filter-002",
        "Develop applications using React.",
        "Potsdam",
    )

    response = client.get(
        "/api/v1/analytics/insights",
        params={
            "period_days": 30,
            "location": "Berlin",
        },
    )

    assert response.status_code == 200

    insights = response.json()["insights"]

    location_insights = [item for item in insights if item["category"] == "location"]

    assert len(location_insights) == 1
    assert "Berlin" in location_insights[0]["title"]


def test_market_insights_return_empty_summary(client):
    response = client.get("/api/v1/analytics/insights")

    assert response.status_code == 200

    data = response.json()

    assert data["summary"] == ("No job-market data was found for the selected periods.")
    assert data["insights"] == []


def test_market_insights_reject_incomplete_date_range(client):
    response = client.get(
        "/api/v1/analytics/insights",
        params={"start_date": "2026-11-01T00:00:00+00:00"},
    )

    assert response.status_code == 422


def test_market_insights_reject_invalid_date_range(client):
    response = client.get(
        "/api/v1/analytics/insights",
        params={
            "start_date": "2026-12-03T00:00:00+00:00",
            "end_date": "2026-12-01T00:00:00+00:00",
        },
    )

    assert response.status_code == 422
