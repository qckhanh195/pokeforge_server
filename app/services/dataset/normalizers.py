import re
import unicodedata


def normalize_text(value):
    if value is None:
        return None

    value = str(value).strip()

    if value in ("", "—", "-"):
        return None

    return value


def normalize_slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower().strip()

    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")

    return value


def normalize_integer(value):
    if value is None:
        return None

    value = str(value).strip()

    if value in ("", "—", "-", "∞"):
        return None

    value = value.replace(",", "")

    try:
        return int(value)
    except ValueError:
        return None


def normalize_priority(value):
    if value is None:
        return 0

    value = str(value).strip()

    if value in ("", "—"):
        return 0

    value = value.replace("+", "")

    try:
        return int(value)
    except ValueError:
        return 0


def normalize_float(value):
    if value is None:
        return None

    try:
        return float(str(value).strip().replace(",", ""))
    except (ValueError, TypeError):
        return None


def normalize_types(value):
    if not value:
        return []

    if isinstance(value, list):
        values = value
    else:
        values = str(value).split(",")

    return [
        normalize_text(item)
        for item in values
        if normalize_text(item)
    ]