import pytest

from app.ingestion.csv_parser import (
    CSVParseError,
    parse_csv_content,
)
from app.ingestion.validators import validate_csv_row

VALID_CSV = """company_name,title,description,source,external_id
SAP,Python Developer,Develop backend services,sample_csv,job-001
"""


def test_parse_valid_csv() -> None:
    rows = parse_csv_content(VALID_CSV)

    assert len(rows) == 1
    assert rows[0].row_number == 2
    assert rows[0].data["company_name"] == "SAP"


def test_reject_missing_required_column() -> None:
    content = "company_name,title\nSAP,Developer"

    with pytest.raises(CSVParseError):
        parse_csv_content(content)


def test_validate_valid_csv_row() -> None:
    row = parse_csv_content(VALID_CSV)[0]

    record, error = validate_csv_row(row)

    assert error is None
    assert record is not None
    assert record.company_name == "SAP"
    assert record.source == "sample_csv"


def test_reject_missing_job_title() -> None:
    content = """company_name,title,description,source,external_id
SAP,,Develop backend services,sample_csv,job-001
"""

    row = parse_csv_content(content)[0]
    record, error = validate_csv_row(row)

    assert record is None
    assert error is not None
    assert "title" in error


def test_reject_empty_csv() -> None:
    with pytest.raises(CSVParseError):
        parse_csv_content("")
