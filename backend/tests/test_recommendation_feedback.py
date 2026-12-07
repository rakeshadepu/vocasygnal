import uuid

import pytest
from sqlalchemy import func, select

from app.models.recommendation_feedback import RecommendationFeedback
from tests.test_candidates import create_candidate
from tests.test_jobs import create_company, create_job


def create_feedback(client, candidate_id, job_id, feedback_status="interested"):
    return client.put(
        f"/api/v1/candidates/{candidate_id}/feedback/{job_id}",
        json={"status": feedback_status},
    )


def test_create_recommendation_feedback(client):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = create_feedback(client, candidate["id"], job["id"])

    assert response.status_code == 200

    data = response.json()
    assert data["candidate_id"] == candidate["id"]
    assert data["job_id"] == job["id"]
    assert data["status"] == "interested"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.parametrize(
    "feedback_status",
    ["interested", "not_interested", "saved", "applied"],
)
def test_create_feedback_with_all_valid_statuses(
    client,
    feedback_status,
):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = create_feedback(
        client,
        candidate["id"],
        job["id"],
        feedback_status,
    )

    assert response.status_code == 200
    assert response.json()["status"] == feedback_status


def test_update_existing_recommendation_feedback(client, db_session):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    first = create_feedback(
        client,
        candidate["id"],
        job["id"],
        "interested",
    )

    second = create_feedback(
        client,
        candidate["id"],
        job["id"],
        "applied",
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]
    assert second.json()["status"] == "applied"

    count = db_session.scalar(select(func.count()).select_from(RecommendationFeedback))

    assert count == 1


def test_invalid_feedback_status_rejected(client):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = create_feedback(
        client,
        candidate["id"],
        job["id"],
        "unknown",
    )

    assert response.status_code == 422


def test_get_recommendation_feedback(client):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    create_feedback(client, candidate["id"], job["id"], "saved")

    response = client.get(f"/api/v1/candidates/{candidate['id']}/feedback")

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert len(data["items"]) == 1
    assert data["items"][0]["status"] == "saved"


def test_recommendation_feedback_pagination(client):
    candidate = create_candidate(client)
    company = create_company(client)

    first_job = create_job(client, company["id"]).json()

    second_job_response = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company["id"],
            "title": "Data Analyst",
            "description": "Python and SQL data analysis",
            "location": "Potsdam",
            "employment_type": "Working Student",
            "source": "test",
            "external_id": "test-job-002",
        },
    )
    assert second_job_response.status_code == 201
    second_job = second_job_response.json()

    create_feedback(client, candidate["id"], first_job["id"], "saved")
    create_feedback(client, candidate["id"], second_job["id"], "interested")

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/feedback",
        params={"page": 1, "page_size": 1},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 2
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert len(data["items"]) == 1


def test_delete_recommendation_feedback(client):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    create_feedback(client, candidate["id"], job["id"])

    response = client.delete(
        f"/api/v1/candidates/{candidate['id']}/feedback/{job['id']}"
    )

    assert response.status_code == 204

    history = client.get(f"/api/v1/candidates/{candidate['id']}/feedback")

    assert history.status_code == 200
    assert history.json()["total"] == 0


def test_feedback_for_missing_candidate_returns_404(client):
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = create_feedback(
        client,
        str(uuid.uuid4()),
        job["id"],
    )

    assert response.status_code == 404


def test_feedback_for_missing_job_returns_404(client):
    candidate = create_candidate(client)

    response = create_feedback(
        client,
        candidate["id"],
        str(uuid.uuid4()),
    )

    assert response.status_code == 404


def test_get_feedback_for_missing_candidate_returns_404(client):
    response = client.get(f"/api/v1/candidates/{uuid.uuid4()}/feedback")

    assert response.status_code == 404


def test_delete_missing_feedback_returns_404(client):
    candidate = create_candidate(client)
    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = client.delete(
        f"/api/v1/candidates/{candidate['id']}/feedback/{job['id']}"
    )

    assert response.status_code == 404
