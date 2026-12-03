def create_company(client):
    response = client.post(
        "/api/v1/companies",
        json={
            "name": "Test Technology GmbH",
            "website": "https://example.com",
            "industry": "Technology",
        },
    )

    assert response.status_code == 201
    return response.json()


def create_job(client, company_id):
    return client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": "Python Developer",
            "description": (
                "Python developer with SQL, FastAPI and backend engineering experience."
            ),
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "test",
            "external_id": "test-job-001",
        },
    )


def test_create_job(client):
    company = create_company(client)

    response = create_job(client, company["id"])

    assert response.status_code == 201
    assert response.json()["title"] == "Python Developer"


def test_duplicate_job_rejected(client):
    company = create_company(client)

    first = create_job(client, company["id"])
    second = create_job(client, company["id"])

    assert first.status_code == 201
    assert second.status_code == 409


def test_filter_jobs_by_location(client):
    company = create_company(client)
    create_job(client, company["id"])

    response = client.get(
        "/api/v1/jobs",
        params={"location": "Berlin"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_missing_job_returns_404(client):
    import uuid

    response = client.get(f"/api/v1/jobs/{uuid.uuid4()}")

    assert response.status_code == 404
