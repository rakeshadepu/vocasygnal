import uuid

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

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations",
        params={
            "page": 1,
            "page_size": 5,
            "min_match": 50,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["items"]) <= 5


def test_candidate_recommendations_invalid_min_match(client):
    candidate = create_candidate(client)

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/recommendations",
        params={"min_match": 120},
    )

    assert response.status_code == 422
