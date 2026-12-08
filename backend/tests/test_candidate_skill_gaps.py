import uuid

from tests.test_candidates import add_skill, create_candidate
from tests.test_jobs import create_company


def create_skill_gap_job(
    client,
    company_id,
    external_id,
    description,
    location="Berlin",
    employment_type="Working Student",
):
    response = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": f"Developer {external_id}",
            "description": description,
            "location": location,
            "employment_type": employment_type,
            "source": "test",
            "external_id": external_id,
        },
    )

    assert response.status_code == 201, response.text
    return response.json()


def get_skill_gaps(client, candidate_id, **params):
    return client.get(
        f"/api/v1/candidates/{candidate_id}/skill-gaps",
        params=params,
    )


def test_skill_gap_demand_aggregation(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_skill_gap_job(
        client,
        company["id"],
        "gap-job-001",
        "Python developer with SQL and FastAPI experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "gap-job-002",
        "Python developer with SQL and Docker experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "gap-job-003",
        "Python developer with React and Docker experience.",
    )

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 200

    data = response.json()

    assert data["jobs_analyzed"] == 3

    gaps = {item["skill_name"]: item for item in data["skill_gaps"]}

    assert gaps["SQL"]["jobs_requiring_skill"] == 2
    assert gaps["Docker"]["jobs_requiring_skill"] == 2

    assert gaps["SQL"]["demand_percentage"] == 66.67
    assert gaps["Docker"]["demand_percentage"] == 66.67

    assert gaps["FastAPI"]["jobs_requiring_skill"] == 1
    assert gaps["React"]["jobs_requiring_skill"] == 1

    assert gaps["FastAPI"]["demand_percentage"] == 33.33
    assert gaps["React"]["demand_percentage"] == 33.33


def test_skill_gap_priority_levels(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_skill_gap_job(
        client,
        company["id"],
        "priority-job-001",
        "Python developer with SQL and Docker experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "priority-job-002",
        "Python developer with SQL and React experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "priority-job-003",
        "Python developer with SQL and FastAPI experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "priority-job-004",
        "Python developer with Docker experience.",
    )

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 200

    gaps = {item["skill_name"]: item for item in response.json()["skill_gaps"]}

    assert gaps["SQL"]["priority"] == "high"
    assert gaps["Docker"]["priority"] == "medium"


def test_skill_gap_results_sorted_by_demand(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_skill_gap_job(
        client,
        company["id"],
        "sort-job-001",
        "Python developer with SQL and Docker experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "sort-job-002",
        "Python developer with SQL and React experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "sort-job-003",
        "Python developer with SQL and FastAPI experience.",
    )

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 200

    gaps = response.json()["skill_gaps"]
    counts = [item["jobs_requiring_skill"] for item in gaps]

    assert counts == sorted(counts, reverse=True)


def test_skill_gap_excludes_negative_feedback(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    first_job = create_skill_gap_job(
        client,
        company["id"],
        "feedback-job-001",
        "Python developer with SQL experience.",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "feedback-job-002",
        "Python developer with SQL experience.",
    )

    feedback_response = client.put(
        f"/api/v1/candidates/{candidate['id']}/feedback/{first_job['id']}",
        json={"status": "not_interested"},
    )

    assert feedback_response.status_code == 200

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 200

    data = response.json()

    assert data["jobs_analyzed"] == 1

    sql_gap = next(item for item in data["skill_gaps"] if item["skill_name"] == "SQL")

    assert sql_gap["jobs_requiring_skill"] == 1
    assert sql_gap["demand_percentage"] == 100.0


def test_skill_gap_location_and_employment_filters(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    create_skill_gap_job(
        client,
        company["id"],
        "filter-job-001",
        "Python developer with SQL experience.",
        location="Berlin",
        employment_type="Working Student",
    )
    create_skill_gap_job(
        client,
        company["id"],
        "filter-job-002",
        "Python developer with Docker experience.",
        location="Potsdam",
        employment_type="Full-time",
    )

    response = get_skill_gaps(
        client,
        candidate["id"],
        location="Berlin",
        employment_type="Working Student",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["jobs_analyzed"] == 1
    assert len(data["skill_gaps"]) == 1
    assert data["skill_gaps"][0]["skill_name"] == "SQL"


def test_skill_gap_example_jobs_are_limited(client):
    candidate = create_candidate(client)
    add_skill(client, candidate["id"], "Python")

    company = create_company(client)

    for index in range(5):
        create_skill_gap_job(
            client,
            company["id"],
            f"example-job-{index:03d}",
            "Python developer with SQL experience.",
        )

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 200

    sql_gap = next(
        item for item in response.json()["skill_gaps"] if item["skill_name"] == "SQL"
    )

    assert sql_gap["jobs_requiring_skill"] == 5
    assert len(sql_gap["example_jobs"]) == 3


def test_skill_gap_missing_candidate(client):
    response = get_skill_gaps(client, str(uuid.uuid4()))

    assert response.status_code == 404


def test_skill_gap_candidate_without_skills(client):
    candidate = create_candidate(client)

    response = get_skill_gaps(client, candidate["id"])

    assert response.status_code == 422
