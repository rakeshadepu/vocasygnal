import uuid

from tests.test_candidates import create_candidate
from tests.test_learning_resources import (
    create_learning_resource,
    setup_learning_goal,
)


def get_learning_progress(client, candidate_id):
    return client.get(f"/api/v1/candidates/{candidate_id}/learning-progress")


def test_learning_progress_empty_roadmap(client):
    candidate = create_candidate(client)
    candidate_id = candidate["id"]

    response = get_learning_progress(client, candidate_id)

    assert response.status_code == 200
    data = response.json()

    assert data["overview"]["total_goals"] == 0
    assert data["overview"]["completion_percentage"] == 0
    assert data["hours"]["total_estimated_hours"] == 0
    assert data["hours"]["completed_hours"] == 0
    assert data["hours"]["remaining_hours"] == 0
    assert data["resources"]["total_resources"] == 0
    assert data["resources"]["completion_percentage"] == 0
    assert data["skill_progress"] == []
    assert data["recent_activity"] == []
    assert data["milestones"]["total_milestones"] == 0
    assert data["milestones"]["completed_milestones"] == 0
    assert data["milestones"]["in_progress_milestones"] == 0
    assert data["milestones"]["planned_milestones"] == 0
    assert data["milestones"]["completion_percentage"] == 0

    assert data["milestone_hours"]["total_estimated_hours"] == 0
    assert data["milestone_hours"]["completed_hours"] == 0
    assert data["milestone_hours"]["remaining_hours"] == 0
    assert data["milestone_hours"]["completion_percentage"] == 0


def test_learning_progress_candidate_not_found(client):
    response = get_learning_progress(client, uuid.uuid4())

    assert response.status_code == 404


def test_learning_progress_goal_and_hours(client):
    candidate, _, goals = setup_learning_goal(client)
    candidate_id = candidate["id"]

    assert len(goals) >= 2

    first_goal_id = goals[0]["id"]
    second_goal_id = goals[1]["id"]

    client.patch(
        f"/api/v1/candidates/{candidate_id}/learning-roadmap/{first_goal_id}",
        json={"status": "completed"},
    )
    client.patch(
        f"/api/v1/candidates/{candidate_id}/learning-roadmap/{second_goal_id}",
        json={"status": "in_progress"},
    )

    response = get_learning_progress(client, candidate_id)

    assert response.status_code == 200
    data = response.json()

    assert data["overview"]["total_goals"] == len(goals)
    assert data["overview"]["completed_goals"] == 1
    assert data["overview"]["in_progress_goals"] == 1

    assert data["overview"]["completion_percentage"] == round(
        100 / len(goals),
        2,
    )

    expected_total = sum(goal["estimated_hours"] for goal in goals)
    expected_completed = goals[0]["estimated_hours"]

    assert data["hours"]["total_estimated_hours"] == expected_total
    assert data["hours"]["completed_hours"] == expected_completed
    assert data["hours"]["remaining_hours"] == (expected_total - expected_completed)


def test_learning_progress_skill_breakdown(client):
    candidate, _, goals = setup_learning_goal(client)

    response = get_learning_progress(client, candidate["id"])

    assert response.status_code == 200

    skill_progress = response.json()["skill_progress"]

    assert len(skill_progress) == len(goals)

    for skill in skill_progress:
        assert skill["skill_name"]
        assert skill["estimated_hours"] > 0
        assert skill["completed_hours"] >= 0
        assert skill["remaining_hours"] >= 0
        assert 0 <= skill["completion_percentage"] <= 100


def test_learning_progress_resource_analytics(client):
    candidate, goal, _ = setup_learning_goal(client)

    resource_response = create_learning_resource(
        client,
        goal["skill_id"],
    )
    assert resource_response.status_code == 201

    resource_id = resource_response.json()["id"]

    progress_response = client.put(
        f"/api/v1/candidates/{candidate['id']}"
        f"/learning-roadmap/{goal['id']}/resources/{resource_id}",
        json={"status": "completed"},
    )
    assert progress_response.status_code == 200

    response = get_learning_progress(client, candidate["id"])

    assert response.status_code == 200
    data = response.json()

    assert data["resources"]["total_resources"] == 1
    assert data["resources"]["completed_resources"] == 1
    assert data["resources"]["completion_percentage"] == 100


def test_learning_progress_milestone_analytics(client):
    candidate, goal, _ = setup_learning_goal(client)
    candidate_id = candidate["id"]

    base_url = (
        f"/api/v1/candidates/{candidate_id}/learning-roadmap/{goal['id']}/milestones"
    )

    milestone_data = [
        {"title": "SQL basics", "estimated_hours": 5},
        {"title": "SQL joins", "estimated_hours": 8},
        {"title": "SQL project", "estimated_hours": 7},
    ]

    milestones = []

    for item in milestone_data:
        response = client.post(base_url, json=item)
        assert response.status_code == 201, response.text
        milestones.append(response.json())

    # Update milestone statuses.
    for milestone, status in zip(
        milestones,
        ["completed", "in_progress", "planned"],
        strict=True,
    ):
        response = client.patch(
            f"{base_url}/{milestone['id']}",
            json={"status": status},
        )
        assert response.status_code == 200, response.text

    response = get_learning_progress(client, candidate_id)

    assert response.status_code == 200
    data = response.json()

    # Overall milestone counts.
    assert data["milestones"]["total_milestones"] == 3
    assert data["milestones"]["completed_milestones"] == 1
    assert data["milestones"]["in_progress_milestones"] == 1
    assert data["milestones"]["planned_milestones"] == 1
    assert data["milestones"]["completion_percentage"] == 33.33

    # Milestone hours.
    assert data["milestone_hours"]["total_estimated_hours"] == 20
    assert data["milestone_hours"]["completed_hours"] == 5
    assert data["milestone_hours"]["remaining_hours"] == 15
    assert data["milestone_hours"]["completion_percentage"] == 25.0

    milestone_activities = [
        activity
        for activity in data["recent_activity"]
        if activity["activity_type"] == "learning_milestone"
    ]

    assert len(milestone_activities) == 3
    assert {activity["status"] for activity in milestone_activities} == {
        "completed",
        "in_progress",
        "planned",
    }

    # Per-skill milestone progress.
    skill = next(
        item for item in data["skill_progress"] if item["skill_id"] == goal["skill_id"]
    )

    assert skill["total_milestones"] == 3
    assert skill["completed_milestones"] == 1
    assert skill["in_progress_milestones"] == 1
    assert skill["planned_milestones"] == 1
    assert skill["milestone_completion_percentage"] == 33.33


def test_learning_progress_recent_activity_limit(client):
    candidate, _, _ = setup_learning_goal(client)

    response = get_learning_progress(client, candidate["id"])

    assert response.status_code == 200

    activities = response.json()["recent_activity"]

    assert len(activities) <= 10

    timestamps = [activity["updated_at"] for activity in activities]

    assert timestamps == sorted(timestamps, reverse=True)
