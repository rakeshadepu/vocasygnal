import csv
import io
from dataclasses import dataclass


class CSVParseError(Exception):
    """Raised when a CSV file cannot be parsed."""


@dataclass(frozen=True)
class ParsedCSVRow:
    row_number: int
    data: dict[str, str | None]


REQUIRED_COLUMNS = {
    "company_name",
    "title",
    "description",
    "source",
    "external_id",
}

OPTIONAL_COLUMNS = {
    "company_website",
    "company_industry",
    "location",
    "employment_type",
    "source_url",
    "posted_at",
}


def parse_csv_content(content: str) -> list[ParsedCSVRow]:
    """Parse CSV text into rows while preserving original row numbers."""

    if not content.strip():
        raise CSVParseError("The uploaded CSV file is empty.")

    reader = csv.DictReader(io.StringIO(content))

    if not reader.fieldnames:
        raise CSVParseError("The CSV file does not contain a header row.")

    headers = [header.strip().lower() if header else "" for header in reader.fieldnames]

    if len(headers) != len(set(headers)):
        raise CSVParseError("The CSV contains duplicate column names.")

    missing_columns = REQUIRED_COLUMNS - set(headers)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise CSVParseError(f"Missing required columns: {missing}")

    unexpected_columns = set(headers) - REQUIRED_COLUMNS - OPTIONAL_COLUMNS

    if unexpected_columns:
        unexpected = ", ".join(sorted(unexpected_columns))
        raise CSVParseError(f"Unexpected columns: {unexpected}")

    rows: list[ParsedCSVRow] = []

    for row_number, raw_row in enumerate(reader, start=2):
        if None in raw_row:
            rows.append(
                ParsedCSVRow(
                    row_number=row_number,
                    data={"__malformed__": "Too many values in CSV row."},
                )
            )
            continue

        normalised_row = {
            (key.strip().lower() if key else ""): value
            for key, value in raw_row.items()
        }

        rows.append(
            ParsedCSVRow(
                row_number=row_number,
                data=normalised_row,
            )
        )

    if not rows:
        raise CSVParseError("The CSV file contains no data rows.")

    return rows
