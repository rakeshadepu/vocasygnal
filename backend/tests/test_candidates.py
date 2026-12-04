import uuid


def create_candidate(client, email="candidate@example.com"):
    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "Test Candidate",
            "email": email,
            "headline": "Aspiring Software Engineer",
            "location": "Potsdam, Germany",
        },
    )

    assert response.status_code == 201
    return response.json()


def add_skill(client, candidate_id, skill_name="Python"):
    return client.post(
        f"/api/v1/candidates/{candidate_id}/skills",
        json={
            "skill_name": skill_name,
            "proficiency": "intermediate",
            "years_experience": 2,
        },
    )


def test_create_candidate(client):
    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "Test Candidate",
            "email": "create@example.com",
            "headline": "Python Developer",
            "location": "Berlin, Germany",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["full_name"] == "Test Candidate"
    assert data["email"] == "create@example.com"
    assert data["skills"] == []


def test_duplicate_candidate_email_rejected(client):
    create_candidate(client, "duplicate@example.com")

    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "Another Candidate",
            "email": "duplicate@example.com",
        },
    )

    assert response.status_code == 409


def test_get_candidate(client):
    candidate = create_candidate(client)

    response = client.get(f"/api/v1/candidates/{candidate['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == candidate["id"]


def test_update_candidate(client):
    candidate = create_candidate(client)

    response = client.patch(
        f"/api/v1/candidates/{candidate['id']}",
        json={
            "headline": "Machine Learning Engineer",
            "location": "Berlin, Germany",
        },
    )

    assert response.status_code == 200
    assert response.json()["headline"] == "Machine Learning Engineer"
    assert response.json()["location"] == "Berlin, Germany"


def test_delete_candidate(client):
    candidate = create_candidate(client)

    response = client.delete(f"/api/v1/candidates/{candidate['id']}")

    assert response.status_code == 204

    get_response = client.get(f"/api/v1/candidates/{candidate['id']}")

    assert get_response.status_code == 404


def test_add_candidate_skill(client):
    candidate = create_candidate(client)

    response = add_skill(client, candidate["id"], "Python")

    assert response.status_code == 201
    assert response.json()["skill_name"] == "Python"
    assert response.json()["proficiency"] == "intermediate"


def test_skill_alias_normalization(client):
    candidate = create_candidate(client)

    response = add_skill(client, candidate["id"], "JS")

    assert response.status_code == 201
    assert response.json()["skill_name"] == "JavaScript"


def test_unsupported_skill_rejected(client):
    candidate = create_candidate(client)

    response = add_skill(
        client,
        candidate["id"],
        "UnknownTechnology123",
    )

    assert response.status_code == 422


def test_duplicate_candidate_skill_rejected(client):
    candidate = create_candidate(client)

    first = add_skill(client, candidate["id"], "Python")
    second = add_skill(client, candidate["id"], "Python")

    assert first.status_code == 201
    assert second.status_code == 409


def test_update_candidate_skill(client):
    candidate = create_candidate(client)

    skill_response = add_skill(client, candidate["id"], "Python")
    association_id = skill_response.json()["id"]

    response = client.patch(
        (f"/api/v1/candidates/{candidate['id']}/skills/{association_id}"),
        json={
            "proficiency": "expert",
            "years_experience": 4,
        },
    )

    assert response.status_code == 200
    assert response.json()["proficiency"] == "expert"
    assert response.json()["years_experience"] == 4


def test_remove_candidate_skill(client):
    candidate = create_candidate(client)

    skill_response = add_skill(client, candidate["id"], "Python")
    association_id = skill_response.json()["id"]

    response = client.delete(
        f"/api/v1/candidates/{candidate['id']}/skills/{association_id}"
    )

    assert response.status_code == 204

    candidate_response = client.get(f"/api/v1/candidates/{candidate['id']}")

    assert candidate_response.status_code == 200
    assert candidate_response.json()["skills"] == []


def test_missing_candidate_returns_404(client):
    candidate_id = uuid.uuid4()

    response = client.get(f"/api/v1/candidates/{candidate_id}")

    assert response.status_code == 404
