import uuid

import pytest

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company, create_job


def test_candidate_recommendations(client):
    candidate = create_candidate(client)

    add_skill(client, candidate["id"], "Python")
    add_skill(client, candidate["id"], "FastAPI")

    company = create_company(client)

    create_job(client, company["id"])

    response = client.get(f"/api/v1/candidates/{candidate['id']}/recommendations")

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["total"] >= 0
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert "items" in data


def test_candidate_recommendations_missing_candidate(client):
    response = client.get(f"/api/v1/candidates/{uuid.uuid4()}/recommendations")

    assert response.status_code == 404


def test_candidate_recommendations_without_skills(client):
    candidate = create_candidate(client)

    response = client.get(f"/api/v1/candidates/{candidate['id']}/recommendations")

    assert response.status_code == 422


def test_candidate_recommendations_pagination(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    for index in range(3):
        response = client.post(
            "/api/v1/jobs",
            json={
                "company_id": company["id"],
                "title": f"Python Developer {index}",
                "description": (
                    "Python developer with SQL, FastAPI and backend engineering "
                    "experience."
                ),
                "location": "Berlin",
                "employment_type": "Working Student",
                "source": "test",
                "external_id": f"pagination-job-{index}",
            },
        )
        assert response.status_code == 201

    endpoint = f"/api/v1/candidates/{candidate['id']}/recommendations"

    full_response = client.get(
        endpoint,
        params={"page": 1, "page_size": 20, "min_match": 0},
    )
    page_one_response = client.get(
        endpoint,
        params={"page": 1, "page_size": 2, "min_match": 0},
    )
    page_two_response = client.get(
        endpoint,
        params={"page": 2, "page_size": 2, "min_match": 0},
    )

    assert full_response.status_code == 200
    assert page_one_response.status_code == 200
    assert page_two_response.status_code == 200

    full_data = full_response.json()
    page_one_data = page_one_response.json()
    page_two_data = page_two_response.json()

    full_ids = [item["job"]["id"] for item in full_data["items"]]
    paginated_ids = [
        item["job"]["id"] for item in page_one_data["items"] + page_two_data["items"]
    ]

    assert full_data["total"] == 3
    assert page_one_data["total"] == full_data["total"]
    assert page_two_data["total"] == full_data["total"]
    assert full_ids == paginated_ids


def test_candidate_recommendations_invalid_min_match(client):
    candidate = create_candidate(client)

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations",
        params={"min_match": 120},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("feedback_status", "should_be_recommended"),
    [
        ("not_interested", False),
        ("applied", False),
        ("interested", True),
        ("saved", True),
    ],
)
def test_candidate_recommendations_respect_feedback(
    client,
    feedback_status,
    should_be_recommended,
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

    response = client.get(f"/api/v1/candidates/{candidate['id']}/recommendations")

    assert response.status_code == 200

    recommended_job_ids = [item["job"]["id"] for item in response.json()["items"]]

    if should_be_recommended:
        assert job["id"] in recommended_job_ids
    else:
        assert job["id"] not in recommended_job_ids


def test_feedback_from_another_candidate_does_not_affect_recommendations(
    client,
):
    candidate = create_candidate(client)
    another_candidate = create_candidate(
        client,
        email="another-candidate@example.com",
    )

    add_skill(client, candidate["id"], "Python")

    company = create_company(client)
    job = create_job(client, company["id"]).json()

    feedback_response = client.put(
        (f"/api/v1/candidates/{another_candidate['id']}/feedback/{job['id']}"),
        json={"status": "not_interested"},
    )

    assert feedback_response.status_code == 200

    response = client.get(f"/api/v1/candidates/{candidate['id']}/recommendations")

    assert response.status_code == 200

    recommended_job_ids = [item["job"]["id"] for item in response.json()["items"]]

    assert job["id"] in recommended_job_ids


def test_positive_feedback_improves_recommendation_ranking(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_job(client, company["id"])

    second_job_response = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company["id"],
            "title": "Python Backend Engineer",
            "description": (
                "Python developer with SQL, FastAPI and backend engineering experience."
            ),
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "test",
            "external_id": "test-job-003",
        },
    )

    assert second_job_response.status_code == 201
    second_job = second_job_response.json()

    feedback_response = client.put(
        f"/api/v1/candidates/{candidate['id']}/feedback/{second_job['id']}",
        json={"status": "saved"},
    )

    assert feedback_response.status_code == 200

    response = client.get(f"/api/v1/candidates/{candidate['id']}/recommendations")

    assert response.status_code == 200

    recommendations = response.json()["items"]

    assert recommendations[0]["job"]["id"] == second_job["id"]
    assert (
        recommendations[0]["personalization_score"]
        > (recommendations[0]["match_percentage"])
    )
    assert recommendations[0]["personalization_reason"] == "You saved this job"
