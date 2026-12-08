import uuid

import pytest

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company, create_job


def get_explanation(client, candidate_id, job_id):
    return client.get(
        f"/api/v1/candidates/{candidate_id}/recommendations/{job_id}/explanation"
    )


def test_recommendation_explanation_with_matched_and_missing_skills(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = get_explanation(client, candidate["id"], job["id"])

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["job"]["id"] == job["id"]

    assert "Python" in data["matched_skills"]
    assert len(data["missing_skills"]) > 0

    assert len(data["skill_score_breakdown"]) > 0

    python_breakdown = next(
        item for item in data["skill_score_breakdown"] if item["skill_name"] == "Python"
    )

    assert python_breakdown["matched"] is True
    assert python_breakdown["proficiency_score"] > 0
    assert python_breakdown["experience_score"] >= 0
    assert python_breakdown["requirement_weight"] >= 1.0


def test_recommendation_explanation_score_consistency(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    explanation_response = get_explanation(
        client,
        candidate["id"],
        job["id"],
    )

    recommendation_response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations"
    )

    assert explanation_response.status_code == 200
    assert recommendation_response.status_code == 200

    explanation = explanation_response.json()

    recommendation = next(
        (
            item
            for item in recommendation_response.json()["items"]
            if item["job"]["id"] == job["id"]
        ),
        None,
    )

    assert recommendation is not None

    assert explanation["match_percentage"] == recommendation["match_percentage"]

    assert (
        explanation["personalization_score"] == recommendation["personalization_score"]
    )


@pytest.mark.parametrize(
    ("feedback_status", "expected_boost", "expected_excluded"),
    [
        ("interested", 5.0, False),
        ("saved", 10.0, False),
        ("not_interested", 0.0, True),
        ("applied", 0.0, True),
    ],
)
def test_recommendation_explanation_feedback_personalization(
    client,
    feedback_status,
    expected_boost,
    expected_excluded,
):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    feedback_response = client.put(
        f"/api/v1/candidates/{candidate['id']}/feedback/{job['id']}",
        json={"status": feedback_status},
    )

    assert feedback_response.status_code == 200

    response = get_explanation(client, candidate["id"], job["id"])

    assert response.status_code == 200

    data = response.json()
    personalization = data["personalization"]

    assert personalization["feedback_status"] == feedback_status
    assert personalization["feedback_boost"] == expected_boost

    assert personalization["excluded_from_recommendations"] is expected_excluded

    assert data["personalization_score"] == min(
        100.0, data["match_percentage"] + expected_boost
    )

    assert (
        personalization["final_personalization_score"] == data["personalization_score"]
    )


def test_recommendation_explanation_without_feedback(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = get_explanation(client, candidate["id"], job["id"])

    assert response.status_code == 200

    personalization = response.json()["personalization"]

    assert personalization["feedback_status"] is None
    assert personalization["feedback_boost"] == 0.0
    assert personalization["reason"] is None
    assert personalization["excluded_from_recommendations"] is False


def test_recommendation_explanation_missing_candidate(client):
    response = get_explanation(
        client,
        str(uuid.uuid4()),
        str(uuid.uuid4()),
    )

    assert response.status_code == 404


def test_recommendation_explanation_missing_job(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    response = get_explanation(
        client,
        candidate["id"],
        str(uuid.uuid4()),
    )

    assert response.status_code == 404


def test_recommendation_explanation_candidate_without_skills(client):
    candidate = create_candidate(client)

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    response = get_explanation(client, candidate["id"], job["id"])

    assert response.status_code == 422
