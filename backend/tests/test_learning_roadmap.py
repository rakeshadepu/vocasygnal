import uuid

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company
from tests.test_skill_prerequisites import create_test_skill


def create_roadmap_job(client, company_id, external_id, description):
    response = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": f"Developer {external_id}",
            "description": description,
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "test",
            "external_id": external_id,
        },
    )

    assert response.status_code == 201, response.text
    return response.json()


def generate_roadmap(client, candidate_id, **params):
    return client.post(
        f"/api/v1/candidates/{candidate_id}/learning-roadmap/generate",
        params=params,
    )


def get_roadmap(client, candidate_id):
    return client.get(f"/api/v1/candidates/{candidate_id}/learning-roadmap")


def test_generate_learning_roadmap(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "roadmap-job-001",
        "Python developer with SQL and FastAPI experience.",
    )
    create_roadmap_job(
        client,
        company["id"],
        "roadmap-job-002",
        "Python developer with SQL and Docker experience.",
    )

    response = generate_roadmap(client, candidate["id"])

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["total_goals"] > 0
    assert data["planned_goals"] == data["total_goals"]
    assert data["completed_goals"] == 0
    assert data["in_progress_goals"] == 0
    assert data["total_estimated_hours"] > 0
    assert data["completion_percentage"] == 0.0
    assert data["completed_estimated_hours"] == 0
    assert data["remaining_estimated_hours"] == data["total_estimated_hours"]
    assert data["ready_goals"] + data["blocked_goals"] == data["total_goals"]

    skill_names = {goal["skill_name"] for goal in data["goals"]}

    assert "SQL" in skill_names
    assert "Docker" in skill_names
    assert "FastAPI" in skill_names

    for goal in data["goals"]:
        assert goal["estimated_hours"] > 0
        assert goal["jobs_requiring_skill"] > 0
        assert goal["demand_percentage"] > 0
        assert goal["priority"] in {"high", "medium", "low"}
        assert goal["stage"] in {
            "foundation",
            "intermediate",
            "advanced",
        }
        assert goal["status"] == "planned"


def test_learning_roadmap_retrieval(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "retrieve-roadmap-001",
        "Python developer with SQL and Docker experience.",
    )

    generate_response = generate_roadmap(client, candidate["id"])
    assert generate_response.status_code == 200

    response = get_roadmap(client, candidate["id"])

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == candidate["id"]
    assert data["total_goals"] == generate_response.json()["total_goals"]


def test_learning_goal_status_update_and_summary(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "status-roadmap-001",
        "Python developer with SQL and Docker experience.",
    )

    generate_response = generate_roadmap(client, candidate["id"])
    assert generate_response.status_code == 200

    goal = generate_response.json()["goals"][0]

    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}",
        json={"status": "in_progress"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["status"] == "in_progress"

    response = get_roadmap(client, candidate["id"])

    assert response.status_code == 200

    data = response.json()

    assert data["in_progress_goals"] == 1
    assert data["planned_goals"] == data["total_goals"] - 1

    completed_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}",
        json={"status": "completed"},
    )

    assert completed_response.status_code == 200
    assert completed_response.json()["status"] == "completed"

    final_response = get_roadmap(client, candidate["id"])

    final_data = final_response.json()

    assert final_data["completed_goals"] == 1
    assert final_data["in_progress_goals"] == 0
    assert final_data["completion_percentage"] == round(
        1 / final_data["total_goals"] * 100,
        2,
    )
    assert final_data["completed_estimated_hours"] == goal["estimated_hours"]
    assert final_data["remaining_estimated_hours"] == (
        final_data["total_estimated_hours"] - goal["estimated_hours"]
    )

    assert final_response.status_code == 200
    assert final_response.json()["completed_goals"] == 1
    assert final_response.json()["in_progress_goals"] == 0


def test_regeneration_preserves_status_and_prevents_duplicates(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "regenerate-roadmap-001",
        "Python developer with SQL and Docker experience.",
    )

    first_response = generate_roadmap(client, candidate["id"])
    assert first_response.status_code == 200

    first_data = first_response.json()
    first_goal = first_data["goals"][0]

    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{first_goal['id']}",
        json={"status": "in_progress"},
    )
    assert update_response.status_code == 200

    second_response = generate_roadmap(client, candidate["id"])
    assert second_response.status_code == 200

    second_data = second_response.json()

    assert second_data["total_goals"] == first_data["total_goals"]

    updated_goal = next(
        goal
        for goal in second_data["goals"]
        if goal["skill_id"] == first_goal["skill_id"]
    )

    assert updated_goal["id"] == first_goal["id"]
    assert updated_goal["status"] == "in_progress"


def test_learning_goal_is_candidate_scoped(client):
    candidate = create_candidate(client)
    another_candidate = create_candidate(
        client,
        email="another-roadmap@example.com",
    )

    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "candidate-scope-roadmap-001",
        "Python developer with SQL experience.",
    )

    generate_response = generate_roadmap(client, candidate["id"])
    assert generate_response.status_code == 200

    goal = generate_response.json()["goals"][0]

    response = client.patch(
        f"/api/v1/candidates/{another_candidate['id']}/learning-roadmap/{goal['id']}",
        json={"status": "completed"},
    )

    assert response.status_code == 404


def test_learning_roadmap_missing_candidate(client):
    response = get_roadmap(client, str(uuid.uuid4()))

    assert response.status_code == 404


def test_learning_roadmap_generation_missing_candidate(client):
    response = generate_roadmap(client, str(uuid.uuid4()))

    assert response.status_code == 404


def test_learning_roadmap_candidate_without_skills(client):
    candidate = create_candidate(client)

    response = generate_roadmap(client, candidate["id"])

    assert response.status_code == 422


def test_learning_goal_missing_goal(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{uuid.uuid4()}",
        json={"status": "completed"},
    )

    assert response.status_code == 404


def create_skill_prerequisite(client, skill_id, prerequisite_skill_id):
    return client.post(
        "/api/v1/skills/prerequisites",
        json={
            "skill_id": skill_id,
            "prerequisite_skill_id": prerequisite_skill_id,
        },
    )


def test_roadmap_orders_prerequisites_before_dependent_skills(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "JavaScript")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "prerequisite-order-001",
        "Experienced JavaScript and SQL developer required.",
    )

    python_id = create_test_skill(client, "Python")
    sql_id = create_test_skill(client, "SQL")

    prerequisite_response = create_skill_prerequisite(
        client,
        sql_id,
        python_id,
    )
    assert prerequisite_response.status_code == 201

    response = generate_roadmap(client, candidate["id"])

    assert response.status_code == 200, response.text

    goals = response.json()["goals"]
    skill_names = [goal["skill_name"] for goal in goals]

    assert "Python" in skill_names
    assert "SQL" in skill_names
    assert skill_names.index("Python") < skill_names.index("SQL")


def test_candidate_existing_prerequisite_is_satisfied(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")
    add_skill(client, candidate["id"], "JavaScript")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "existing-prerequisite-001",
        "Experienced JavaScript and SQL developer required.",
    )

    python_id = create_test_skill(client, "Python")
    sql_id = create_test_skill(client, "SQL")

    prerequisite_response = create_skill_prerequisite(
        client,
        sql_id,
        python_id,
    )
    assert prerequisite_response.status_code == 201

    response = generate_roadmap(client, candidate["id"])

    assert response.status_code == 200, response.text

    data = response.json()

    sql_goal = next(goal for goal in data["goals"] if goal["skill_name"] == "SQL")

    assert sql_goal["is_ready"] is True
    assert sql_goal["missing_prerequisites"] == []
    assert "Python" in sql_goal["prerequisites"]

    assert "Python" not in {goal["skill_name"] for goal in data["goals"]}


def test_roadmap_exposes_missing_prerequisites(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "JavaScript")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "missing-prerequisite-001",
        "Experienced JavaScript and SQL developer required.",
    )

    python_id = create_test_skill(client, "Python")
    sql_id = create_test_skill(client, "SQL")

    prerequisite_response = create_skill_prerequisite(
        client,
        sql_id,
        python_id,
    )
    assert prerequisite_response.status_code == 201

    response = generate_roadmap(client, candidate["id"])

    assert response.status_code == 200, response.text

    data = response.json()

    sql_goal = next(goal for goal in data["goals"] if goal["skill_name"] == "SQL")

    assert sql_goal["is_ready"] is False
    assert "Python" in sql_goal["missing_prerequisites"]

    python_goal = next(goal for goal in data["goals"] if goal["skill_name"] == "Python")

    assert sql_goal["is_blocked"] is True
    assert python_goal["is_blocked"] is False

    complete_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{sql_goal['id']}",
        json={"status": "completed"},
    )
    assert complete_response.status_code == 200

    updated_response = get_roadmap(client, candidate["id"])
    assert updated_response.status_code == 200

    updated_data = updated_response.json()
    completed_sql = next(
        goal for goal in updated_data["goals"] if goal["skill_name"] == "SQL"
    )

    assert completed_sql["status"] == "completed"
    assert completed_sql["is_ready"] is True
    assert completed_sql["is_blocked"] is False
    assert updated_data["blocked_goals"] == 0

    assert data["blocked_goals"] >= 1
    assert data["ready_goals"] + data["blocked_goals"] == data["total_goals"]

    assert python_goal["is_ready"] is True


def test_regeneration_preserves_prerequisite_goal_progress(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "JavaScript")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "prerequisite-progress-001",
        "Experienced JavaScript and SQL developer required.",
    )

    python_id = create_test_skill(client, "Python")
    sql_id = create_test_skill(client, "SQL")

    prerequisite_response = create_skill_prerequisite(
        client,
        sql_id,
        python_id,
    )
    assert prerequisite_response.status_code == 201

    first_response = generate_roadmap(client, candidate["id"])
    assert first_response.status_code == 200, first_response.text

    python_goal = next(
        goal
        for goal in first_response.json()["goals"]
        if goal["skill_name"] == "Python"
    )

    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{python_goal['id']}",
        json={"status": "in_progress"},
    )
    assert update_response.status_code == 200

    second_response = generate_roadmap(client, candidate["id"])
    assert second_response.status_code == 200, second_response.text

    updated_python_goal = next(
        goal
        for goal in second_response.json()["goals"]
        if goal["skill_name"] == "Python"
    )

    assert updated_python_goal["id"] == python_goal["id"]
    assert updated_python_goal["status"] == "in_progress"


def test_roadmap_prioritizes_in_progress_goals(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        "progress-priority-001",
        "Python developer with SQL, Docker and FastAPI experience.",
    )

    response = generate_roadmap(client, candidate["id"])
    assert response.status_code == 200, response.text

    goals = response.json()["goals"]
    assert len(goals) >= 2

    planned_goal = goals[0]

    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{planned_goal['id']}",
        json={"status": "in_progress"},
    )
    assert update_response.status_code == 200

    updated_response = get_roadmap(client, candidate["id"])
    assert updated_response.status_code == 200

    updated_goals = updated_response.json()["goals"]

    assert updated_goals[0]["id"] == planned_goal["id"]
    assert updated_goals[0]["status"] == "in_progress"


def test_roadmap_updates_market_demand_and_preserves_progress(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    # Initial market: SQL is more frequently required than Docker.
    create_roadmap_job(
        client,
        company["id"],
        "market-demand-sql-001",
        "Python developer with SQL experience required.",
    )
    create_roadmap_job(
        client,
        company["id"],
        "market-demand-sql-002",
        "Python developer with SQL experience required.",
    )
    create_roadmap_job(
        client,
        company["id"],
        "market-demand-docker-001",
        "Python developer with Docker experience required.",
    )

    first_response = generate_roadmap(client, candidate["id"])
    assert first_response.status_code == 200, first_response.text

    first_data = first_response.json()

    sql_goal = next(goal for goal in first_data["goals"] if goal["skill_name"] == "SQL")
    docker_goal = next(
        goal for goal in first_data["goals"] if goal["skill_name"] == "Docker"
    )

    initial_sql_demand = sql_goal["demand_percentage"]
    initial_docker_demand = docker_goal["demand_percentage"]

    assert initial_sql_demand > initial_docker_demand

    # Start learning SQL.
    update_response = client.patch(
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{sql_goal['id']}",
        json={"status": "in_progress"},
    )
    assert update_response.status_code == 200

    # Market changes: three additional jobs require Docker.
    for index in range(1, 4):
        create_roadmap_job(
            client,
            company["id"],
            f"market-demand-docker-new-{index}",
            "Python developer with Docker experience required.",
        )

    second_response = generate_roadmap(client, candidate["id"])
    assert second_response.status_code == 200, second_response.text

    second_data = second_response.json()

    updated_sql = next(
        goal for goal in second_data["goals"] if goal["skill_name"] == "SQL"
    )
    updated_docker = next(
        goal for goal in second_data["goals"] if goal["skill_name"] == "Docker"
    )

    # Market demand must be recalculated.
    assert updated_sql["demand_percentage"] < initial_sql_demand
    assert updated_docker["demand_percentage"] > initial_docker_demand

    # Existing learning progress must survive regeneration.
    assert updated_sql["id"] == sql_goal["id"]
    assert updated_sql["status"] == "in_progress"

    # Priority must reflect the changed demand.
    assert updated_docker["priority"] == "high"
    assert updated_sql["priority"] == "medium"


def setup_learning_milestone_goal(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_roadmap_job(
        client,
        company["id"],
        f"milestone-roadmap-{uuid.uuid4()}",
        "Python developer with SQL and Docker experience.",
    )

    response = generate_roadmap(client, candidate["id"])
    assert response.status_code == 200, response.text

    sql_goal = next(
        goal for goal in response.json()["goals"] if goal["skill_name"] == "SQL"
    )

    return candidate, sql_goal


def test_learning_goal_milestone_progress(client):
    candidate, goal = setup_learning_milestone_goal(client)

    base_url = (
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/milestones"
    )

    first = client.post(
        base_url,
        json={
            "title": "Learn SQL basics",
            "description": "Understand queries and filtering.",
            "estimated_hours": 5,
        },
    )
    assert first.status_code == 201, first.text

    second = client.post(
        base_url,
        json={
            "title": "Practice SQL joins",
            "description": "Practice joins and relationships.",
            "estimated_hours": 8,
        },
    )
    assert second.status_code == 201, second.text

    update = client.patch(
        f"{base_url}/{first.json()['id']}",
        json={"status": "completed"},
    )
    assert update.status_code == 200, update.text
    assert update.json()["completed_at"] is not None

    roadmap = get_roadmap(client, candidate["id"])
    assert roadmap.status_code == 200

    updated_goal = next(
        item for item in roadmap.json()["goals"] if item["id"] == goal["id"]
    )

    assert updated_goal["total_milestones"] == 2
    assert updated_goal["completed_milestones"] == 1
    assert updated_goal["milestone_completion_percentage"] == 50.0


def test_learning_goal_cannot_complete_with_unfinished_milestones(client):
    candidate, goal = setup_learning_milestone_goal(client)

    base_url = (
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/milestones"
    )

    milestone = client.post(
        base_url,
        json={
            "title": "Complete SQL exercises",
            "estimated_hours": 6,
        },
    )
    assert milestone.status_code == 201, milestone.text

    goal_url = f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}"

    response = client.patch(
        goal_url,
        json={"status": "completed"},
    )

    assert response.status_code == 422
    assert "milestones" in response.json()["detail"].lower()

    # Complete the milestone and retry.
    milestone_update = client.patch(
        f"{base_url}/{milestone.json()['id']}",
        json={"status": "completed"},
    )
    assert milestone_update.status_code == 200

    completed_response = client.patch(
        goal_url,
        json={"status": "completed"},
    )

    assert completed_response.status_code == 200
    assert completed_response.json()["status"] == "completed"
    assert completed_response.json()["completed_milestones"] == 1
    assert completed_response.json()["milestone_completion_percentage"] == 100.0


def test_roadmap_regeneration_preserves_milestone_progress(client):
    candidate, goal = setup_learning_milestone_goal(client)

    base_url = (
        f"/api/v1/candidates/{candidate['id']}/learning-roadmap/{goal['id']}/milestones"
    )

    milestone = client.post(
        base_url,
        json={
            "title": "Build SQL project",
            "estimated_hours": 10,
        },
    )
    assert milestone.status_code == 201, milestone.text

    milestone_id = milestone.json()["id"]

    update = client.patch(
        f"{base_url}/{milestone_id}",
        json={"status": "in_progress"},
    )
    assert update.status_code == 200

    regeneration = generate_roadmap(client, candidate["id"])
    assert regeneration.status_code == 200, regeneration.text

    milestones = client.get(base_url)
    assert milestones.status_code == 200

    preserved = next(item for item in milestones.json() if item["id"] == milestone_id)

    assert preserved["status"] == "in_progress"

    regenerated_goal = next(
        item for item in regeneration.json()["goals"] if item["id"] == goal["id"]
    )

    assert regenerated_goal["total_milestones"] == 1
    assert regenerated_goal["completed_milestones"] == 0
    assert regenerated_goal["milestone_completion_percentage"] == 0.0
