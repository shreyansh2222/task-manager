from typing import Any


def normalize_title(value: Any) -> str:
    """
    Normalize and validate task title.

    - Trim surrounding whitespace
    - Reject empty / whitespace-only values
    - Enforce max length
    """
    if value is None:
        raise ValueError("Title is required")

    title = str(value).strip()
    if title == "":
        raise ValueError("Title cannot be empty")
    if len(title) > 255:
        raise ValueError("Title is too long (max 255 characters)")
    return title


def normalize_description(value: Any) -> str | None:
    """
    Normalize optional description.

    - If None: keep None
    - Trim surrounding whitespace
    - Convert whitespace-only to None
    - Enforce max length
    """
    if value is None:
        return None

    desc = str(value).strip()
    if desc == "":
        return None
    if len(desc) > 1000:
        raise ValueError("Description is too long (max 1000 characters)")
    return desc

