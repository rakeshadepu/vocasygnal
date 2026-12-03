import pytest

from app.skills.extractor import extract_skills


def test_extracts_multiple_skills() -> None:
    description = (
        "We are looking for a Python developer with experience "
        "in FastAPI, PostgreSQL, Docker, React and AWS."
    )

    result = extract_skills(description)

    assert result == [
        "AWS",
        "Docker",
        "FastAPI",
        "PostgreSQL",
        "Python",
        "React",
    ]


@pytest.mark.parametrize(
    ("alias", "expected"),
    [
        ("Postgres", "PostgreSQL"),
        ("postgresql", "PostgreSQL"),
        ("JS", "JavaScript"),
        ("K8s", "Kubernetes"),
        ("sklearn", "Scikit-learn"),
        ("GCP", "Google Cloud"),
        ("powerbi", "Power BI"),
    ],
)
def test_normalizes_skill_aliases(
    alias: str,
    expected: str,
) -> None:
    assert extract_skills(f"We require experience with {alias}.") == [expected]


@pytest.mark.parametrize(
    "description",
    [
        "",
        "   ",
        "We are looking for a motivated team player.",
    ],
)
def test_returns_empty_for_descriptions_without_skills(
    description: str,
) -> None:
    assert extract_skills(description) == []


def test_does_not_match_short_skills_inside_other_words() -> None:
    description = (
        "We need someone who can write reports and work with business stakeholders."
    )

    result = extract_skills(description)

    assert "R" not in result
    assert "C" not in result
    assert "Go" not in result


def test_does_not_return_duplicate_skills() -> None:
    description = (
        "Python is required. We use Python, python3 and Python for backend development."
    )

    assert extract_skills(description) == ["Python"]


def test_matches_case_insensitively() -> None:
    assert extract_skills("Experience with FASTAPI and docker.") == [
        "Docker",
        "FastAPI",
    ]


def test_matches_multi_word_skills() -> None:
    description = "Experience with Spring   Boot, Google Cloud and GitHub Actions."

    assert extract_skills(description) == [
        "GitHub Actions",
        "Google Cloud",
        "Spring Boot",
    ]
