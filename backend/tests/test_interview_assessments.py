from datetime import UTC, date, datetime, timedelta


def create_candidate(client, email: str) -> str:
    response = client.post(
        "/api/v1/candidates",
        json={
            "full_name": "Interview Test Candidate",
            "email": email,
            "headline": "Data Science Student",
            "location": "Potsdam",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_application(client, candidate_id: str, external_id: str) -> str:
    company = client.post(
        "/api/v1/companies",
        json={
            "name": f"Interview {external_id} GmbH",
            "website": f"https://{external_id}.example",
            "industry": "Technology",
        },
    )
    assert company.status_code == 201, company.text

    job = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company.json()["id"],
            "title": f"Developer {external_id}",
            "description": "Python, SQL and FastAPI.",
            "location": "Berlin",
            "employment_type": "Working Student",
            "source": "interview_assessment_test",
            "external_id": external_id,
        },
    )
    assert job.status_code == 201, job.text

    application = client.post(
        f"/api/v1/candidates/{candidate_id}/applications",
        json={
            "job_id": job.json()["id"],
            "status": "applied",
            "application_date": date.today().isoformat(),
        },
    )
    assert application.status_code == 201, application.text
    return application.json()["id"]


def interview_payload(
    *,
    round_number: int = 1,
    scheduled_at: datetime | None = None,
) -> dict:
    scheduled_at = scheduled_at or (datetime.now(UTC) + timedelta(days=2))
    return {
        "round_number": round_number,
        "title": f"Interview Round {round_number}",
        "interview_type": "technical",
        "scheduled_at": scheduled_at.isoformat(),
        "duration_minutes": 60,
        "location": "Berlin",
        "meeting_url": "https://meet.example.com/interview",
        "interviewer_name": "Alex",
        "interviewer_email": "alex@example.com",
        "preparation_notes": "Review Python and SQL.",
    }


def assessment_payload(
    *,
    title: str = "Python Coding Assessment",
    assigned_at: datetime | None = None,
    due_at: datetime | None = None,
) -> dict:
    assigned_at = assigned_at or datetime.now(UTC)
    due_at = due_at or (assigned_at + timedelta(days=5))

    return {
        "title": title,
        "assessment_type": "coding_test",
        "instructions": "Complete the Python coding exercises.",
        "assessment_url": "https://assessment.example.com/test",
        "assigned_at": assigned_at.isoformat(),
        "due_at": due_at.isoformat(),
    }


def application_path(candidate_id: str, application_id: str) -> str:
    return f"/api/v1/candidates/{candidate_id}/applications/{application_id}"


# ---------------------------------------------------------------------------
# Interview round CRUD
# ---------------------------------------------------------------------------


def test_interview_crud(client):
    candidate_id = create_candidate(client, "interview-crud@example.com")
    application_id = create_application(client, candidate_id, "interview-crud-001")
    path = f"{application_path(candidate_id, application_id)}/interviews"

    created = client.post(path, json=interview_payload())
    assert created.status_code == 201, created.text

    interview = created.json()
    interview_id = interview["id"]

    assert interview["round_number"] == 1
    assert interview["title"] == "Interview Round 1"
    assert interview["status"] == "scheduled"
    assert interview["outcome"] == "pending"

    listed = client.get(path)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["id"] == interview_id

    detail = client.get(f"{path}/{interview_id}")
    assert detail.status_code == 200
    assert detail.json()["id"] == interview_id

    updated = client.patch(
        f"{path}/{interview_id}",
        json={
            "status": "completed",
            "outcome": "positive",
            "feedback": "Strong technical performance.",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"
    assert updated.json()["outcome"] == "positive"
    assert updated.json()["feedback"] == "Strong technical performance."

    deleted = client.delete(f"{path}/{interview_id}")
    assert deleted.status_code == 204

    missing = client.get(f"{path}/{interview_id}")
    assert missing.status_code == 404


def test_interview_duplicate_round_number_returns_conflict(client):
    candidate_id = create_candidate(client, "interview-duplicate@example.com")
    application_id = create_application(client, candidate_id, "interview-duplicate-001")
    path = f"{application_path(candidate_id, application_id)}/interviews"

    first = client.post(path, json=interview_payload(round_number=1))
    assert first.status_code == 201, first.text

    duplicate = client.post(path, json=interview_payload(round_number=1))
    assert duplicate.status_code == 409


def test_interview_round_numbers_can_differ(client):
    candidate_id = create_candidate(client, "interview-rounds@example.com")
    application_id = create_application(client, candidate_id, "interview-rounds-001")
    path = f"{application_path(candidate_id, application_id)}/interviews"

    first = client.post(path, json=interview_payload(round_number=1))
    second = client.post(path, json=interview_payload(round_number=2))

    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text

    listed = client.get(path)
    assert listed.status_code == 200
    assert listed.json()["total"] == 2


def test_interview_update_duplicate_round_number_returns_conflict(client):
    candidate_id = create_candidate(client, "interview-update-duplicate@example.com")
    application_id = create_application(
        client, candidate_id, "interview-update-duplicate-001"
    )
    path = f"{application_path(candidate_id, application_id)}/interviews"

    first = client.post(path, json=interview_payload(round_number=1))
    second = client.post(path, json=interview_payload(round_number=2))

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.patch(
        f"{path}/{second.json()['id']}",
        json={"round_number": 1},
    )
    assert response.status_code == 409


# ---------------------------------------------------------------------------
# Technical assessment CRUD
# ---------------------------------------------------------------------------


def test_assessment_crud(client):
    candidate_id = create_candidate(client, "assessment-crud@example.com")
    application_id = create_application(client, candidate_id, "assessment-crud-001")
    path = f"{application_path(candidate_id, application_id)}/assessments"

    created = client.post(path, json=assessment_payload())
    assert created.status_code == 201, created.text

    assessment = created.json()
    assessment_id = assessment["id"]

    assert assessment["title"] == "Python Coding Assessment"
    assert assessment["assessment_type"] == "coding_test"
    assert assessment["status"] == "pending"

    listed = client.get(path)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["id"] == assessment_id

    detail = client.get(f"{path}/{assessment_id}")
    assert detail.status_code == 200

    submitted_at = datetime.now(UTC) + timedelta(days=1)
    updated = client.patch(
        f"{path}/{assessment_id}",
        json={
            "status": "submitted",
            "submitted_at": submitted_at.isoformat(),
            "submission_url": "https://github.com/example/submission",
            "result_notes": "Submitted successfully.",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "submitted"
    assert updated.json()["submission_url"] == ("https://github.com/example/submission")

    deleted = client.delete(f"{path}/{assessment_id}")
    assert deleted.status_code == 204

    missing = client.get(f"{path}/{assessment_id}")
    assert missing.status_code == 404


# ---------------------------------------------------------------------------
# Candidate and application ownership
# ---------------------------------------------------------------------------


def test_interviews_are_isolated_between_candidates(client):
    candidate_id = create_candidate(client, "interview-owner@example.com")
    other_candidate_id = create_candidate(client, "interview-other@example.com")

    application_id = create_application(client, candidate_id, "interview-owner-001")

    path = f"{application_path(candidate_id, application_id)}/interviews"
    created = client.post(path, json=interview_payload())
    assert created.status_code == 201

    other_path = f"{application_path(other_candidate_id, application_id)}/interviews"

    assert client.get(other_path).status_code == 404

    foreign_detail = client.get(f"{other_path}/{created.json()['id']}")
    assert foreign_detail.status_code == 404


def test_assessments_are_isolated_between_candidates(client):
    candidate_id = create_candidate(client, "assessment-owner@example.com")
    other_candidate_id = create_candidate(client, "assessment-other@example.com")

    application_id = create_application(client, candidate_id, "assessment-owner-001")

    path = f"{application_path(candidate_id, application_id)}/assessments"
    created = client.post(path, json=assessment_payload())
    assert created.status_code == 201

    other_path = f"{application_path(other_candidate_id, application_id)}/assessments"

    assert client.get(other_path).status_code == 404

    foreign_detail = client.get(f"{other_path}/{created.json()['id']}")
    assert foreign_detail.status_code == 404


def test_missing_candidate_returns_404(client):
    response = client.get(
        "/api/v1/candidates/"
        "00000000-0000-0000-0000-000000000001"
        "/interview-assessments/upcoming"
    )
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def test_interview_rejects_invalid_url(client):
    candidate_id = create_candidate(client, "interview-invalid-url@example.com")
    application_id = create_application(
        client, candidate_id, "interview-invalid-url-001"
    )
    path = f"{application_path(candidate_id, application_id)}/interviews"

    payload = interview_payload()
    payload["meeting_url"] = "javascript:alert(1)"

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_interview_rejects_timezone_naive_datetime(client):
    candidate_id = create_candidate(client, "interview-naive-date@example.com")
    application_id = create_application(
        client, candidate_id, "interview-naive-date-001"
    )
    path = f"{application_path(candidate_id, application_id)}/interviews"

    payload = interview_payload()
    payload["scheduled_at"] = "2030-01-15T10:00:00"

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_interview_rejects_invalid_duration(client):
    candidate_id = create_candidate(client, "interview-duration@example.com")
    application_id = create_application(client, candidate_id, "interview-duration-001")
    path = f"{application_path(candidate_id, application_id)}/interviews"

    payload = interview_payload()
    payload["duration_minutes"] = 1500

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_assessment_rejects_invalid_url(client):
    candidate_id = create_candidate(client, "assessment-invalid-url@example.com")
    application_id = create_application(
        client, candidate_id, "assessment-invalid-url-001"
    )
    path = f"{application_path(candidate_id, application_id)}/assessments"

    payload = assessment_payload()
    payload["assessment_url"] = "javascript:alert(1)"

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_assessment_rejects_timezone_naive_datetime(client):
    candidate_id = create_candidate(client, "assessment-naive-date@example.com")
    application_id = create_application(
        client, candidate_id, "assessment-naive-date-001"
    )
    path = f"{application_path(candidate_id, application_id)}/assessments"

    payload = assessment_payload()
    payload["assigned_at"] = "2030-01-15T10:00:00"

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_assessment_rejects_due_date_before_assigned_date(client):
    candidate_id = create_candidate(client, "assessment-date-order@example.com")
    application_id = create_application(
        client, candidate_id, "assessment-date-order-001"
    )
    path = f"{application_path(candidate_id, application_id)}/assessments"

    assigned_at = datetime.now(UTC)
    payload = assessment_payload(
        assigned_at=assigned_at,
        due_at=assigned_at - timedelta(days=1),
    )

    response = client.post(path, json=payload)
    assert response.status_code == 422


def test_assessment_requires_assigned_at(client):
    candidate_id = create_candidate(client, "assessment-required-date@example.com")
    application_id = create_application(
        client, candidate_id, "assessment-required-date-001"
    )
    path = f"{application_path(candidate_id, application_id)}/assessments"

    payload = assessment_payload()
    payload.pop("assigned_at")

    response = client.post(path, json=payload)
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Upcoming schedule
# ---------------------------------------------------------------------------


def test_upcoming_schedule_returns_future_scheduled_items(client):
    candidate_id = create_candidate(client, "upcoming-schedule@example.com")
    application_id = create_application(client, candidate_id, "upcoming-schedule-001")

    base_path = application_path(candidate_id, application_id)

    interview_path = f"{base_path}/interviews"
    assessment_path = f"{base_path}/assessments"

    future_early = datetime.now(UTC) + timedelta(days=2)
    future_late = datetime.now(UTC) + timedelta(days=5)

    first_interview = client.post(
        interview_path,
        json=interview_payload(
            round_number=1,
            scheduled_at=future_late,
        ),
    )
    second_interview = client.post(
        interview_path,
        json=interview_payload(
            round_number=2,
            scheduled_at=future_early,
        ),
    )

    assert first_interview.status_code == 201, first_interview.text
    assert second_interview.status_code == 201, second_interview.text

    assigned_at = datetime.now(UTC)
    future_assessment = client.post(
        assessment_path,
        json=assessment_payload(
            assigned_at=assigned_at,
            due_at=future_late,
        ),
    )
    assert future_assessment.status_code == 201, future_assessment.text

    past_assessment = client.post(
        assessment_path,
        json=assessment_payload(
            title="Past Assessment",
            assigned_at=assigned_at - timedelta(days=10),
            due_at=assigned_at - timedelta(days=2),
        ),
    )
    assert past_assessment.status_code == 201, past_assessment.text

    # A completed interview must not appear in the upcoming schedule.
    completed_interview = client.post(
        interview_path,
        json=interview_payload(
            round_number=3,
            scheduled_at=future_early,
        ),
    )
    assert completed_interview.status_code == 201

    update = client.patch(
        f"{interview_path}/{completed_interview.json()['id']}",
        json={"status": "completed"},
    )
    assert update.status_code == 200

    response = client.get(
        f"/api/v1/candidates/{candidate_id}/interview-assessments/upcoming"
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert len(data["interviews"]) == 2
    assert len(data["assessments"]) == 1

    interview_dates = [item["scheduled_at"] for item in data["interviews"]]
    assert interview_dates == sorted(interview_dates)

    assert data["assessments"][0]["id"] == future_assessment.json()["id"]


def test_upcoming_schedule_is_candidate_scoped(client):
    candidate_id = create_candidate(client, "upcoming-owner@example.com")
    other_candidate_id = create_candidate(client, "upcoming-other@example.com")

    application_id = create_application(client, candidate_id, "upcoming-owner-001")

    path = f"{application_path(candidate_id, application_id)}/interviews"
    created = client.post(path, json=interview_payload())
    assert created.status_code == 201

    response = client.get(
        f"/api/v1/candidates/{other_candidate_id}/interview-assessments/upcoming"
    )

    assert response.status_code == 200
    assert response.json()["interviews"] == []
    assert response.json()["assessments"] == []


# ---------------------------------------------------------------------------
# Application deletion cascade
# ---------------------------------------------------------------------------


def test_application_deletion_removes_interviews_and_assessments(client):
    candidate_id = create_candidate(client, "application-cascade@example.com")
    application_id = create_application(client, candidate_id, "application-cascade-001")

    base_path = application_path(candidate_id, application_id)

    interview = client.post(
        f"{base_path}/interviews",
        json=interview_payload(),
    )
    assessment = client.post(
        f"{base_path}/assessments",
        json=assessment_payload(),
    )

    assert interview.status_code == 201, interview.text
    assert assessment.status_code == 201, assessment.text

    deleted = client.delete(base_path)
    assert deleted.status_code == 204

    assert client.get(f"{base_path}/interviews").status_code == 404
    assert client.get(f"{base_path}/assessments").status_code == 404
