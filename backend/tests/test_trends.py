from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from tests.test_skill_integration import create_company, create_job


def create_trend_jobs(client: TestClient) -> None:
    company_id = create_company(client)

    create_job(
        client,
        company_id,
        "trend-001",
        "Python FastAPI backend development",
    )

    create_job(
        client,
        company_id,
        "trend-002",
        "Python Django backend development",
    )

    create_job(
        client,
        company_id,
        "trend-003",
        "Java Spring Boot development",
    )


def test_job_trends_returns_grouped_data(client: TestClient) -> None:
    create_trend_jobs(client)

    start = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    end = (datetime.now(UTC) + timedelta(days=1)).isoformat()

    response = client.get(
        "/api/v1/analytics/jobs/trends",
        params={
            "start_date": start,
            "end_date": end,
            "granularity": "day",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["granularity"] == "day"
    assert data["total"] == 3
    assert len(data["items"]) >= 1


def test_skill_trends_returns_skill_demand(client: TestClient) -> None:
    create_trend_jobs(client)

    start = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    end = (datetime.now(UTC) + timedelta(days=1)).isoformat()

    response = client.get(
        "/api/v1/analytics/skills/Python/trends",
        params={
            "start_date": start,
            "end_date": end,
            "granularity": "day",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["skill_name"] == "Python"
    assert data["total"] == 2


def test_skill_trends_returns_404_for_unknown_skill(
    client: TestClient,
) -> None:
    start = datetime.now(UTC).isoformat()
    end = (datetime.now(UTC) + timedelta(days=1)).isoformat()

    response = client.get(
        "/api/v1/analytics/skills/UnknownSkill/trends",
        params={
            "start_date": start,
            "end_date": end,
        },
    )

    assert response.status_code == 404


def test_job_trends_rejects_invalid_date_range(
    client: TestClient,
) -> None:
    now = datetime.now(UTC)

    response = client.get(
        "/api/v1/analytics/jobs/trends",
        params={
            "start_date": (now + timedelta(days=1)).isoformat(),
            "end_date": now.isoformat(),
        },
    )

    assert response.status_code == 422


def test_job_trends_rejects_invalid_granularity(
    client: TestClient,
) -> None:
    now = datetime.now(UTC)

    response = client.get(
        "/api/v1/analytics/jobs/trends",
        params={
            "start_date": (now - timedelta(days=1)).isoformat(),
            "end_date": now.isoformat(),
            "granularity": "year",
        },
    )

    assert response.status_code == 422
