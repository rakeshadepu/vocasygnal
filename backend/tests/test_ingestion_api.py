from sqlalchemy import func, select

from app.models.company import Company
from app.models.job import Job

CSV_HEADER = "company_name,title,description,source,external_id\n"

VALID_ROW = (
    "Acme GmbH,Python Developer,"
    "Develop backend services using Python and FastAPI,"
    "test_source,job-001\n"
)


def upload_csv(client, content: str, filename: str = "jobs.csv"):
    return client.post(
        "/api/v1/ingestion/csv",
        files={
            "file": (
                filename,
                content.encode("utf-8"),
                "text/csv",
            )
        },
    )


def test_upload_valid_csv(client):
    response = upload_csv(client, CSV_HEADER + VALID_ROW)

    assert response.status_code == 200
    assert response.json() == {
        "total_rows": 1,
        "imported": 1,
        "duplicates": 0,
        "rejected": 0,
        "errors": [],
    }


def test_duplicate_job_is_counted(client):
    first = upload_csv(client, CSV_HEADER + VALID_ROW)
    second = upload_csv(client, CSV_HEADER + VALID_ROW)

    assert first.status_code == 200
    assert second.status_code == 200

    result = second.json()
    assert result["total_rows"] == 1
    assert result["imported"] == 0
    assert result["duplicates"] == 1
    assert result["rejected"] == 0


def test_invalid_row_is_rejected(client):
    invalid_row = (
        "Acme GmbH,,"
        "Develop backend services using Python and FastAPI,"
        "test_source,job-002\n"
    )

    response = upload_csv(client, CSV_HEADER + invalid_row)

    assert response.status_code == 200

    result = response.json()
    assert result["total_rows"] == 1
    assert result["imported"] == 0
    assert result["duplicates"] == 0
    assert result["rejected"] == 1
    assert len(result["errors"]) == 1
    assert result["errors"][0]["row_number"] == 2
    assert "title" in result["errors"][0]["reason"]


def test_valid_rows_import_when_another_row_is_invalid(client):
    invalid_row = (
        "Acme GmbH,,"
        "Develop backend services using Python and FastAPI,"
        "test_source,job-002\n"
    )

    response = upload_csv(
        client,
        CSV_HEADER + VALID_ROW + invalid_row,
    )

    assert response.status_code == 200

    result = response.json()
    assert result["total_rows"] == 2
    assert result["imported"] == 1
    assert result["duplicates"] == 0
    assert result["rejected"] == 1


def test_company_is_reused_for_multiple_jobs(client, db_session):
    second_row = (
        "acme gmbh,Backend Developer,"
        "Build backend applications using Python and PostgreSQL,"
        "test_source,job-003\n"
    )

    response = upload_csv(
        client,
        CSV_HEADER + VALID_ROW + second_row,
    )

    assert response.status_code == 200

    result = response.json()
    assert result["imported"] == 2
    assert result["rejected"] == 0

    company_count = db_session.scalar(select(func.count()).select_from(Company))
    job_count = db_session.scalar(select(func.count()).select_from(Job))

    assert company_count == 1
    assert job_count == 2


def test_csv_with_missing_required_columns_returns_400(client):
    response = upload_csv(
        client,
        "company_name,title\nAcme GmbH,Python Developer\n",
    )

    assert response.status_code == 400
    assert "Missing required columns" in response.json()["detail"]


def test_non_csv_file_returns_400(client):
    response = upload_csv(
        client,
        CSV_HEADER + VALID_ROW,
        filename="jobs.txt",
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Please upload a CSV file."


def test_unsupported_encoding_returns_400(client):
    response = client.post(
        "/api/v1/ingestion/csv",
        files={
            "file": (
                "jobs.csv",
                b"\xff\xfe\xfa",
                "text/csv",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "CSV file must use UTF-8 encoding."


def test_oversized_csv_returns_413(client):
    from app.api.v1.endpoints.ingestion import MAX_CSV_SIZE

    oversized_content = b"a" * (MAX_CSV_SIZE + 1)

    response = client.post(
        "/api/v1/ingestion/csv",
        files={
            "file": (
                "jobs.csv",
                oversized_content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "CSV file cannot exceed 5 MB."
