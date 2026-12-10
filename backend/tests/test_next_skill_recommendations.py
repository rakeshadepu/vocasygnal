import uuid

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company
from tests.test_learning_resources import create_learning_resource
from tests.test_learning_roadmap import (
    create_roadmap_job,
    generate_roadmap,
)
from tests.test_skill_prerequisites import create_test_skill


def setup_next_skill_recommendations(
    client,
    email="candidate@example.com",
):
    candidate = create_candidate(client, email=email)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        f"next-skill-{uuid.uuid4()}",
        "Python developer with SQL, Docker and FastAPI experience.",
    )
    create_roadmap_job(
        client,
        company["id"],
        f"next-skill-{uuid.uuid4()}",
        "Python developer with SQL and Docker experience.",
    )

    roadmap_response = generate_roadmap(client, candidate["id"])
    assert roadmap_response.status_code == 200, roadmap_response.text

    return candidate, roadmap_response.json()["goals"]


def get_next_skill_recommendations(client, candidate_id, **params):
    return client.get(
        f"/api/v1/candidates/{candidate_id}/next-skill-recommendations",
        params=params,
    )


def test_next_skill_recommendations(client):
    candidate, goals = setup_next_skill_recommendations(client)

    response = get_next_skill_recommendations(client, candidate["id"])

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["jobs_analyzed"] > 0
    assert data["total_recommendations"] > 0

    goal_skill_ids = {goal["skill_id"] for goal in goals}

    for item in data["recommendations"]:
        assert item["skill_id"] in goal_skill_ids
        assert item["priority"] in {"high", "medium", "low"}
        assert item["stage"] in {
            "foundation",
            "intermediate",
            "advanced",
        }
        assert 0 <= item["opportunity_score"] <= 100
        assert item["estimated_hours"] > 0
        assert item["recommendation_reason"]
        assert item["learning_status"] in {
            "planned",
            "in_progress",
        }
        assert isinstance(item["is_ready"], bool)
        assert isinstance(item["missing_prerequisites"], list)

    scores = [item["opportunity_score"] for item in data["recommendations"]]

    assert scores == sorted(scores, reverse=True)


def test_next_skill_recommendations_exclude_completed_goals(client):
    candidate, goals = setup_next_skill_recommendations(client)

    completed_goal = goals[0]

    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{completed_goal['id']}",
        json={"status": "completed"},
    )
    assert update_response.status_code == 200

    response = get_next_skill_recommendations(client, candidate["id"])

    assert response.status_code == 200, response.text

    recommended_skill_ids = {
        item["skill_id"] for item in response.json()["recommendations"]
    }

    assert completed_goal["skill_id"] not in recommended_skill_ids


def test_next_skill_recommendations_include_only_uncompleted_resources(client):
    candidate, goals = setup_next_skill_recommendations(client)

    sql_goal = next(goal for goal in goals if goal["skill_name"] == "SQL")

    resource = create_learning_resource(
        client,
        sql_goal["skill_id"],
        title="SQL Fundamentals",
    )
    assert resource.status_code == 201, resource.text

    progress_response = client.put(
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{sql_goal['id']}"
        f"/resources/{resource.json()['id']}",
        json={"status": "completed"},
    )
    assert progress_response.status_code == 200

    response = get_next_skill_recommendations(client, candidate["id"])

    assert response.status_code == 200, response.text

    sql_recommendation = next(
        item
        for item in response.json()["recommendations"]
        if item["skill_id"] == sql_goal["skill_id"]
    )

    resource_ids = {item["resource"]["id"] for item in sql_recommendation["resources"]}

    assert resource.json()["id"] not in resource_ids


def test_next_skill_recommendations_respect_limit(client):
    candidate, _ = setup_next_skill_recommendations(client)

    response = get_next_skill_recommendations(
        client,
        candidate["id"],
        limit=1,
    )

    assert response.status_code == 200, response.text
    assert len(response.json()["recommendations"]) <= 1


def test_next_skill_recommendations_missing_candidate(client):
    response = get_next_skill_recommendations(
        client,
        str(uuid.uuid4()),
    )

    assert response.status_code == 404


def test_next_skill_recommendations_candidate_without_skills(client):
    candidate = create_candidate(client)

    response = get_next_skill_recommendations(client, candidate["id"])

    assert response.status_code == 422


def test_next_skill_recommendations_invalid_limit(client):
    candidate, _ = setup_next_skill_recommendations(client)

    response = get_next_skill_recommendations(
        client,
        candidate["id"],
        limit=0,
    )

    assert response.status_code == 422


def test_next_skill_readiness_and_prerequisite_score_penalty(client):
    candidate_without_prerequisite, _ = setup_next_skill_recommendations(
        client,
        email="without-prerequisite@example.com",
    )

    candidate_with_prerequisite, _ = setup_next_skill_recommendations(
        client,
        email="with-prerequisite@example.com",
    )

    # Give the second candidate the prerequisite skill.
    add_skill(
        client,
        candidate_with_prerequisite["id"],
        "Java",
    )

    java_id = create_test_skill(client, "Java")
    sql_id = create_test_skill(client, "SQL")

    prerequisite_response = client.post(
        "/api/v1/skills/prerequisites",
        json={
            "skill_id": sql_id,
            "prerequisite_skill_id": java_id,
        },
    )
    assert prerequisite_response.status_code == 201, prerequisite_response.text

    # Regenerate both roadmaps after creating the global prerequisite.
    for candidate in (
        candidate_without_prerequisite,
        candidate_with_prerequisite,
    ):
        roadmap_response = generate_roadmap(
            client,
            candidate["id"],
        )
        assert roadmap_response.status_code == 200, roadmap_response.text

    without_response = get_next_skill_recommendations(
        client,
        candidate_without_prerequisite["id"],
    )

    with_response = get_next_skill_recommendations(
        client,
        candidate_with_prerequisite["id"],
    )

    assert without_response.status_code == 200, without_response.text
    assert with_response.status_code == 200, with_response.text

    without_sql = next(
        item
        for item in without_response.json()["recommendations"]
        if item["skill_name"] == "SQL"
    )

    with_sql = next(
        item
        for item in with_response.json()["recommendations"]
        if item["skill_name"] == "SQL"
    )

    assert without_sql["is_ready"] is False
    assert "Java" in without_sql["missing_prerequisites"]

    assert with_sql["is_ready"] is True
    assert with_sql["missing_prerequisites"] == []

    assert without_sql["opportunity_score"] < with_sql["opportunity_score"]
