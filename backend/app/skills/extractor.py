import re

from app.skills.catalog import SKILL_CATALOG


def _build_alias_pattern(alias: str) -> re.Pattern[str]:
    escaped_alias = re.escape(alias)

    # Allow flexible whitespace between words in multi-word aliases.
    escaped_alias = escaped_alias.replace(r"\ ", r"\s+")

    return re.compile(
        rf"(?<!\w){escaped_alias}(?!\w)",
        flags=re.IGNORECASE,
    )


def extract_skills(description: str) -> list[str]:
    if not description or not description.strip():
        return []

    matched_skills: set[str] = set()

    for canonical_name, metadata in SKILL_CATALOG.items():
        aliases = metadata["aliases"]

        if not isinstance(aliases, list):
            continue

        for alias in aliases:
            if _build_alias_pattern(alias).search(description):
                matched_skills.add(canonical_name)
                break

    return sorted(matched_skills)
