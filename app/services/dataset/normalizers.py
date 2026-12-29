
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


def normalize_measurement(value, measurement_type):
    """
    Chuẩn hóa chiều cao về mét và cân nặng về kg.

    Ví dụ:
    height:
        0.7 m  -> 0.7
        70 cm  -> 0.7
        7 dm   -> 0.7

    weight:
        6.9 kg -> 6.9
        6900 g -> 6.9
        69 hg  -> 6.9
    """

    if value is None:
        return None

    raw = str(value).strip().lower()

    if raw in ("", "—", "-", "unknown", "n/a"):
        return None

    raw = raw.replace(",", ".")

    match = re.search(
        r"[-+]?\d*\.?\d+",
        raw
    )

    if not match:
        return None

    try:
        number = float(match.group())
    except ValueError:
        return None

    unit = raw[match.end():].strip()

    if measurement_type == "height":
        if unit.startswith("cm"):
            number /= 100
        elif unit.startswith("dm"):
            number /= 10
        elif unit.startswith("mm"):
            number /= 1000
        elif unit.startswith("m"):
            pass
        elif unit.startswith("ft"):
            number *= 0.3048
        elif unit:
            return None

    elif measurement_type == "weight":
        if unit.startswith("g"):
            number /= 1000
        elif unit.startswith("hg"):
            number /= 10
        elif unit.startswith("lb") or unit.startswith("lbs"):
            number *= 0.45359237
        elif unit.startswith("kg"):
            pass
        elif unit:
            return None

    else:
        raise ValueError(
            "measurement_type must be 'height' or 'weight'"
        )

    return number


def normalize_image_urls(value):
    """
    Chuẩn hóa URL ảnh thành list[str].
    Chấp nhận:
    - Một URL dạng string.
    - Một danh sách URL.
    - None.
    """

    if value is None:
        return []

    if isinstance(value, str):
        values = [value]

    elif isinstance(value, (list, tuple, set)):
        values = value

    else:
        return []

    result = []

    for item in values:
        if not isinstance(item, str):
            continue

        url = item.strip()

        if not url:
            continue

        if not url.startswith(("http://", "https://")):
            continue

        if url not in result:
            result.append(url)

    return result


def normalize_types(value):
    if not value:
        return []

    if isinstance(value, list):
        values = value
    else:
        values = str(value).split(",")

    result = []

    for item in values:
        text = normalize_text(item)

        if text and text not in result:
            result.append(text)

    return result
