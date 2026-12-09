import uuid

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company
from tests.test_learning_roadmap import (
    create_roadmap_job,
    generate_roadmap,
)


def setup_learning_goal(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        f"learning-resource-{uuid.uuid4()}",
        "Python developer with SQL and Docker experience.",
    )

    response = generate_roadmap(client, candidate["id"])
    assert response.status_code == 200, response.text

    goals = response.json()["goals"]
    sql_goal = next(goal for goal in goals if goal["skill_name"] == "SQL")

    return candidate, sql_goal, goals


def create_learning_resource(
    client,
    skill_id,
    *,
    url=None,
    title="SQL Fundamentals",
    difficulty="beginner",
    cost_type="free",
    resource_type="course",
):
    return client.post(
        "/api/v1/learning-resources",
        json={
            "title": title,
            "description": "Learn practical SQL fundamentals.",
            "url": url or f"https://example.com/{uuid.uuid4()}",
            "provider": "Example Academy",
            "resource_type": resource_type,
            "difficulty": difficulty,
            "cost_type": cost_type,
            "estimated_hours": 10,
            "skill_ids": [str(skill_id)],
        },
    )


def test_create_learning_resource(client):
    candidate, goal, _ = setup_learning_goal(client)

    response = create_learning_resource(client, goal["skill_id"])

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["title"] == "SQL Fundamentals"
    assert data["provider"] == "Example Academy"
    assert data["resource_type"] == "course"
    assert data["difficulty"] == "beginner"
    assert data["cost_type"] == "free"
    assert goal["skill_id"] in data["skill_ids"]
    assert "SQL" in data["skill_names"]


def test_duplicate_learning_resource_url(client):
    _, goal, _ = setup_learning_goal(client)

    url = f"https://example.com/{uuid.uuid4()}"

    first = create_learning_resource(
        client,
        goal["skill_id"],
        url=url,
    )
    assert first.status_code == 201, first.text

    second = create_learning_resource(
        client,
        goal["skill_id"],
        url=url,
    )

    assert second.status_code == 409


def test_create_learning_resource_with_invalid_skill(client):
    response = create_learning_resource(
        client,
        uuid.uuid4(),
    )

    assert response.status_code == 404


def test_learning_resource_catalog_filters(client):
    _, goal, _ = setup_learning_goal(client)

    free_resource = create_learning_resource(
        client,
        goal["skill_id"],
        difficulty="beginner",
        cost_type="free",
    )
    assert free_resource.status_code == 201

    paid_resource = create_learning_resource(
        client,
        goal["skill_id"],
        difficulty="advanced",
        cost_type="paid",
    )
    assert paid_resource.status_code == 201

    response = client.get(
        "/api/v1/learning-resources",
        params={
            "cost_type": "free",
            "difficulty": "beginner",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["cost_type"] == "free"
    assert data[0]["difficulty"] == "beginner"


def test_recommend_learning_resources_for_goal(client):
    candidate, goal, _ = setup_learning_goal(client)

    resource = create_learning_resource(
        client,
        goal["skill_id"],
    )
    assert resource.status_code == 201

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/resources"
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["goal_id"] == goal["id"]
    assert data["skill_name"] == "SQL"
    assert data["total_resources"] == 1
    assert data["resources"][0]["resource"]["id"] == resource.json()["id"]
    assert data["resources"][0]["status"] is None


def test_learning_resource_recommendation_ranking(client):
    candidate, goal, _ = setup_learning_goal(client)

    beginner_free = create_learning_resource(
        client,
        goal["skill_id"],
        difficulty="beginner",
        cost_type="free",
        title="SQL Beginner Free",
    )
    advanced_paid = create_learning_resource(
        client,
        goal["skill_id"],
        difficulty="advanced",
        cost_type="paid",
        title="SQL Advanced Paid",
    )

    assert beginner_free.status_code == 201
    assert advanced_paid.status_code == 201

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/resources"
    )

    assert response.status_code == 200

    resources = response.json()["resources"]

    assert resources[0]["resource"]["id"] == beginner_free.json()["id"]
    assert resources[1]["resource"]["id"] == advanced_paid.json()["id"]


def test_learning_resource_progress_create_and_update(client):
    candidate, goal, _ = setup_learning_goal(client)

    resource = create_learning_resource(
        client,
        goal["skill_id"],
    )
    assert resource.status_code == 201

    resource_id = resource.json()["id"]

    endpoint = (
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{goal['id']}"
        f"/resources/{resource_id}"
    )

    first_response = client.put(
        endpoint,
        json={"status": "in_progress"},
    )

    assert first_response.status_code == 200, first_response.text
    assert first_response.json()["status"] == "in_progress"

    progress_id = first_response.json()["id"]

    second_response = client.put(
        endpoint,
        json={"status": "completed"},
    )

    assert second_response.status_code == 200
    assert second_response.json()["status"] == "completed"
    assert second_response.json()["id"] == progress_id

    recommendations = client.get(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/resources"
    )

    assert recommendations.status_code == 200

    item = recommendations.json()["resources"][0]

    assert item["status"] == "completed"
    assert item["progress_id"] == progress_id


def test_learning_resource_progress_candidate_scoped(client):
    candidate, goal, _ = setup_learning_goal(client)

    another_candidate = create_candidate(
        client,
        email=f"another-{uuid.uuid4()}@example.com",
    )

    resource = create_learning_resource(
        client,
        goal["skill_id"],
    )
    assert resource.status_code == 201

    response = client.put(
        f"/api/v1/candidates/{another_candidate['id']}"
        f"/learning-roadmap/{goal['id']}"
        f"/resources/{resource.json()['id']}",
        json={"status": "completed"},
    )

    assert response.status_code == 404


def test_learning_resource_progress_rejects_unrelated_skill(client):
    candidate, sql_goal, goals = setup_learning_goal(client)

    docker_goal = next(goal for goal in goals if goal["skill_name"] == "Docker")

    resource = create_learning_resource(
        client,
        docker_goal["skill_id"],
    )
    assert resource.status_code == 201

    response = client.put(
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{sql_goal['id']}"
        f"/resources/{resource.json()['id']}",
        json={"status": "completed"},
    )

    assert response.status_code == 422


def test_learning_resource_missing_goal(client):
    candidate = create_candidate(client)

    response = client.get(
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{uuid.uuid4()}/resources"
    )

    assert response.status_code == 404


def test_learning_resource_missing_resource(client):
    candidate, goal, _ = setup_learning_goal(client)

    response = client.put(
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{goal['id']}"
        f"/resources/{uuid.uuid4()}",
        json={"status": "completed"},
    )

    assert response.status_code == 404
