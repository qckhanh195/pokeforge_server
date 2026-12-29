import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = Path(r"D:\PythonClaw\Pokemon\pokechamp_data")


DATASET_FILES = {
    "pokemon": "pokemon.json",
    "abilities": "abilities.json",
    "moves": "moves.json",
    "items": "items.json",
    "featured_teams": "featured_teams.json",
}


def load_json(filename: str) -> list[dict]:
    file_path = DATASET_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            f"{filename} must contain a JSON array."
        )

    if not all(isinstance(item, dict) for item in data):
        raise ValueError(
            f"{filename} contains invalid records."
        )

    return data


def load_all_datasets() -> dict[str, list[dict]]:
    return {
        entity: load_json(filename)
        for entity, filename in DATASET_FILES.items()
    }