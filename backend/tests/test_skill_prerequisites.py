import uuid

from tests.test_candidates import add_skill, create_candidate


def create_test_skill(client, name):
    candidate = create_candidate(
        client,
        email=f"{name.lower().replace(' ', '.')}@example.com",
    )
    response = add_skill(client, candidate["id"], name)
    assert response.status_code in (200, 201), response.text

    data = response.json()
    return data["skill_id"]


def create_prerequisite(client, skill_id, prerequisite_skill_id):
    return client.post(
        "/api/v1/skills/prerequisites",
        json={
            "skill_id": str(skill_id),
            "prerequisite_skill_id": str(prerequisite_skill_id),
        },
    )


def test_create_skill_prerequisite(client):
    python_id = create_test_skill(client, "Python")
    ml_id = create_test_skill(client, "Scikit-learn")

    response = create_prerequisite(client, ml_id, python_id)

    assert response.status_code == 201, response.text
    data = response.json()

    assert data["skill_id"] == str(ml_id)
    assert data["prerequisite_skill_id"] == str(python_id)
    assert data["prerequisite_skill_name"] == "Python"


def test_duplicate_skill_prerequisite(client):
    python_id = create_test_skill(client, "Python")
    ml_id = create_test_skill(client, "Scikit-learn")

    first = create_prerequisite(client, ml_id, python_id)
    assert first.status_code == 201

    second = create_prerequisite(client, ml_id, python_id)
    assert second.status_code == 409


def test_self_prerequisite_rejected(client):
    python_id = create_test_skill(client, "Python")

    response = create_prerequisite(client, python_id, python_id)

    assert response.status_code == 409


def test_circular_prerequisite_rejected(client):
    python_id = create_test_skill(client, "Python")
    ml_id = create_test_skill(client, "Scikit-learn")
    tensorflow_id = create_test_skill(client, "TensorFlow")

    assert create_prerequisite(client, ml_id, python_id).status_code == 201
    assert create_prerequisite(client, tensorflow_id, ml_id).status_code == 201

    response = create_prerequisite(client, python_id, tensorflow_id)

    assert response.status_code == 409


def test_missing_skill_rejected(client):
    python_id = create_test_skill(client, "Python")

    response = create_prerequisite(client, uuid.uuid4(), python_id)

    assert response.status_code == 404


def test_list_skill_prerequisites(client):
    python_id = create_test_skill(client, "Python")
    ml_id = create_test_skill(client, "Scikit-learn")

    create_prerequisite(client, ml_id, python_id)

    response = client.get(f"/api/v1/skills/{ml_id}/prerequisites")

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["prerequisites"][0]["prerequisite_skill_name"] == "Python"


def test_delete_skill_prerequisite(client):
    python_id = create_test_skill(client, "Python")
    ml_id = create_test_skill(client, "Scikit-learn")

    create_prerequisite(client, ml_id, python_id)

    response = client.delete(f"/api/v1/skills/{ml_id}/prerequisites/{python_id}")

    assert response.status_code == 204

    listing = client.get(f"/api/v1/skills/{ml_id}/prerequisites")

    assert listing.status_code == 200
    assert listing.json()["total"] == 0
