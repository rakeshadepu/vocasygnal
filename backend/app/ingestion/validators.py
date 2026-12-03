from pydantic import ValidationError

from app.ingestion.csv_parser import ParsedCSVRow
from app.schemas.ingestion import IngestionRecord


def validate_csv_row(
    row: ParsedCSVRow,
) -> tuple[IngestionRecord | None, str | None]:
    """Validate one parsed CSV row."""

    if "__malformed__" in row.data:
        return None, str(row.data["__malformed__"])

    try:
        record = IngestionRecord.model_validate(row.data)
        return record, None

    except ValidationError as exc:
        errors = []

        for error in exc.errors():
            field = ".".join(str(part) for part in error["loc"])
            message = error["msg"]
            errors.append(f"{field}: {message}")

        return None, "; ".join(errors)
