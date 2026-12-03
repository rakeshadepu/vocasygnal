from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class IngestionRecord(BaseModel):
    """Validated representation of one CSV job record."""

    model_config = ConfigDict(str_strip_whitespace=True)

    company_name: str = Field(min_length=2, max_length=255)
    company_website: HttpUrl | None = None
    company_industry: str | None = Field(default=None, max_length=150)

    title: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=20)

    location: str | None = Field(default=None, max_length=255)
    employment_type: str | None = Field(default=None, max_length=100)

    source: str = Field(min_length=2, max_length=100)
    external_id: str = Field(min_length=1, max_length=255)

    source_url: HttpUrl | None = None
    posted_at: datetime | None = None

    @field_validator(
        "company_website",
        "company_industry",
        "location",
        "employment_type",
        "source_url",
        "posted_at",
        mode="before",
    )
    @classmethod
    def empty_optional_values(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None

        return value


class IngestionRowError(BaseModel):
    row_number: int
    reason: str


class IngestionResponse(BaseModel):
    total_rows: int
    imported: int
    duplicates: int
    rejected: int
    errors: list[IngestionRowError] = Field(default_factory=list)
