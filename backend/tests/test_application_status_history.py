from datetime import date


def create_candidate(client, email: str = "history-test@example.com") -> str:
    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "History Test Candidate",
            "email": email,
            "headline": "Data Science Student",
            "location": "Potsdam",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_application(client, candidate_id: str) -> str:
    company = client.post(
        "/api/v1/companies",
        json={
            "name": "History Test GmbH",
            "website": "https://history-test.example",
            "industry": "Technology",
        },
    )
    assert company.status_code == 201

    job = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company.json()["id"],
            "title": "Python Developer",
            "description": "Python and FastAPI development.",
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "history_test",
            "external_id": "history-job-001",
        },
    )
    assert job.status_code == 201

    application = client.post(
        f"/api/v1/candidates/{candidate_id}/applications",
        json={
            "job_id": job.json()["id"],
            "status": "applied",
            "application_date": date.today().isoformat(),
        },
    )
    assert application.status_code == 201
    return application.json()["id"]


def test_initial_application_status_is_recorded(client):
    candidate_id = create_candidate(client)
    application_id = create_application(client, candidate_id)

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}/history"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["previous_status"] is None
    assert data["items"][0]["new_status"] == "applied"


def test_actual_status_transition_is_recorded(client):
    candidate_id = create_candidate(client)
    application_id = create_application(client, candidate_id)

    update = client.patch(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}",
        json={"status": "interview"},
    )
    assert update.status_code == 200

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}/history"
    )

    assert response.status_code == 200
    items = response.json()["items"]

    assert len(items) == 2
    assert items[0]["new_status"] == "applied"
    assert items[1]["previous_status"] == "applied"
    assert items[1]["new_status"] == "interview"


def test_same_status_does_not_create_history_event(client):
    candidate_id = create_candidate(client)
    application_id = create_application(client, candidate_id)

    response = client.patch(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}",
        json={"status": "applied"},
    )
    assert response.status_code == 200

    history = client.get(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}/history"
    )

    assert history.status_code == 200
    assert history.json()["total"] == 1


def test_non_status_update_does_not_create_history_event(client):
    candidate_id = create_candidate(client)
    application_id = create_application(client, candidate_id)

    response = client.patch(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}",
        json={"notes": "Preparing for interview."},
    )
    assert response.status_code == 200

    history = client.get(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}/history"
    )

    assert history.status_code == 200
    assert history.json()["total"] == 1


def test_history_is_scoped_to_candidate(client):
    candidate_id = create_candidate(client)
    other_candidate_id = create_candidate(
        client,
        email="history-other-test@example.com",
    )
    application_id = create_application(client, candidate_id)

    response = client.get(
        f"/api/v1/candidates/{other_candidate_id}/applications/{application_id}/history"
    )

    assert response.status_code == 404


def test_history_is_deleted_with_application(client):
    candidate_id = create_candidate(client)
    application_id = create_application(client, candidate_id)

    delete_response = client.delete(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}"
    )
    assert delete_response.status_code == 204

    history_response = client.get(
        f"/api/v1/candidates/{candidate_id}/applications/{application_id}/history"
    )
    assert history_response.status_code == 404
