from datetime import date, timedelta


def create_candidate(client, email: str = "insights-test@example.com") -> str:
    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "Insights Test Candidate",
            "email": email,
            "headline": "Data Science Student",
            "location": "Potsdam",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_application(
    client,
    candidate_id: str,
    external_id: str,
    *,
    status: str = "applied",
    follow_up_date: date | None = None,
) -> str:
    company = client.post(
        "/api/v1/companies",
        json={
            "name": f"Insights {external_id} GmbH",
            "website": f"https://{external_id}.example",
            "industry": "Technology",
        },
    )
    assert company.status_code == 201

    job = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company.json()["id"],
            "title": f"Developer {external_id}",
            "description": "Python, SQL and data engineering.",
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "insights_test",
            "external_id": external_id,
        },
    )
    assert job.status_code == 201

    application_date = (
        min(date.today(), follow_up_date)
        if follow_up_date is not None
        else date.today()
    )

    payload = {
        "job_id": job.json()["id"],
        "status": status,
        "application_date": application_date.isoformat(),
    }

    if follow_up_date is not None:
        payload["follow_up_date"] = follow_up_date.isoformat()

    application = client.post(
        f"/api/v1/candidates/{candidate_id}/applications",
        json=payload,
    )
    assert application.status_code == 201

    return application.json()["id"]


def test_insights_aggregate_application_statuses(client):
    candidate_id = create_candidate(client)

    create_application(client, candidate_id, "insights-applied-001", status="applied")
    create_application(
        client, candidate_id, "insights-interview-002", status="interview"
    )
    create_application(client, candidate_id, "insights-offer-003", status="offer")
    create_application(client, candidate_id, "insights-rejected-004", status="rejected")
    create_application(
        client, candidate_id, "insights-withdrawn-005", status="withdrawn"
    )

    response = client.get(f"/api/v1/candidates/{candidate_id}/application-insights")

    assert response.status_code == 200
    data = response.json()

    assert data["total_applications"] == 5
    assert data["active_applications"] == 3
    assert data["interview_count"] == 1
    assert data["offer_count"] == 1
    assert data["rejected_count"] == 1

    assert data["status_counts"]["applied"] == 1
    assert data["status_counts"]["interview"] == 1
    assert data["status_counts"]["offer"] == 1
    assert data["status_counts"]["rejected"] == 1
    assert data["status_counts"]["withdrawn"] == 1

    assert data["offer_rate"] == 0.2
    assert data["interview_progression_rate"] == 0.4


def test_insights_follow_up_counts(client):
    candidate_id = create_candidate(client)
    today = date.today()

    create_application(
        client,
        candidate_id,
        "followup-overdue-001",
        follow_up_date=today - timedelta(days=1),
    )
    create_application(
        client,
        candidate_id,
        "followup-today-002",
        follow_up_date=today,
    )
    create_application(
        client,
        candidate_id,
        "followup-upcoming-003",
        follow_up_date=today + timedelta(days=7),
    )
    create_application(
        client,
        candidate_id,
        "followup-later-004",
        follow_up_date=today + timedelta(days=8),
    )

    response = client.get(f"/api/v1/candidates/{candidate_id}/application-insights")

    assert response.status_code == 200
    data = response.json()

    assert data["overdue_follow_ups"] == 1
    assert data["upcoming_follow_ups"] == 2


def test_follow_up_lists_exclude_closed_applications(client):
    candidate_id = create_candidate(client)
    yesterday = date.today() - timedelta(days=1)

    create_application(
        client,
        candidate_id,
        "followup-active-001",
        status="applied",
        follow_up_date=yesterday,
    )
    create_application(
        client,
        candidate_id,
        "followup-rejected-002",
        status="rejected",
        follow_up_date=yesterday,
    )
    create_application(
        client,
        candidate_id,
        "followup-withdrawn-003",
        status="withdrawn",
        follow_up_date=yesterday,
    )

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/application-insights/follow-ups",
        params={"kind": "overdue"},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["status"] == "applied"


def test_follow_ups_support_date_range_and_pagination(client):
    candidate_id = create_candidate(client)
    today = date.today()

    create_application(
        client,
        candidate_id,
        "followup-range-001",
        follow_up_date=today + timedelta(days=1),
    )
    create_application(
        client,
        candidate_id,
        "followup-range-002",
        follow_up_date=today + timedelta(days=2),
    )
    create_application(
        client,
        candidate_id,
        "followup-range-003",
        follow_up_date=today + timedelta(days=3),
    )

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/application-insights/follow-ups",
        params={
            "kind": "all",
            "start_date": (today + timedelta(days=2)).isoformat(),
            "end_date": (today + timedelta(days=3)).isoformat(),
            "page": 1,
            "page_size": 1,
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 2
    assert len(data["items"]) == 1
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert data["total_pages"] == 2


def test_follow_up_rejects_invalid_date_range(client):
    candidate_id = create_candidate(client)
    today = date.today()

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/application-insights/follow-ups",
        params={
            "start_date": (today + timedelta(days=5)).isoformat(),
            "end_date": today.isoformat(),
        },
    )

    assert response.status_code == 422


def test_insights_are_scoped_to_candidate(client):
    candidate_id = create_candidate(client)
    other_candidate_id = create_candidate(
        client,
        email="insights-other-test@example.com",
    )

    create_application(
        client,
        candidate_id,
        "insights-scope-001",
    )

    response = client.get(
        f"/api/v1/candidates/{other_candidate_id}/application-insights"
    )

    assert response.status_code == 200
    assert response.json()["total_applications"] == 0
