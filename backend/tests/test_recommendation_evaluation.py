import uuid

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company, create_job


def test_recommendation_evaluation_with_saved_job(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    feedback_response = client.put(
        f"/api/v1/candidates/{candidate['id']}/feedback/{job['id']}",
        json={"status": "saved"},
    )
    assert feedback_response.status_code == 200

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations/evaluation",
        params={"k": 1},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["k"] == 1
    assert data["recommendations_evaluated"] == 1
    assert data["relevant_feedback_count"] == 1
    assert data["precision_at_k"] == 1.0
    assert data["recall_at_k"] == 1.0
    assert data["ndcg_at_k"] == 1.0


def test_recommendation_evaluation_without_feedback(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations/evaluation"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["relevant_feedback_count"] == 0
    assert data["precision_at_k"] == 0.0
    assert data["recall_at_k"] == 0.0
    assert data["ndcg_at_k"] == 0.0


def test_recommendation_evaluation_missing_candidate(client):
    response = client.get(
        f"/api/v1/candidates/{uuid.uuid4()}/recommendations/evaluation"
    )

    assert response.status_code == 404


def test_recommendation_evaluation_without_candidate_skills(client):
    candidate = create_candidate(client)

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations/evaluation"
    )

    assert response.status_code == 422


def test_recommendation_evaluation_invalid_k(client):
    candidate = create_candidate(client)

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations/evaluation",
        params={"k": 101},
    )

    assert response.status_code == 422
