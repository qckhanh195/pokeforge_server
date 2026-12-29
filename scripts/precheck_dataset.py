
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(r"D:\PythonClaw\Pokemon\pokechamp_data")

FILES = [
    "pokemon.json",
    "abilities.json",
    "moves.json",
    "items.json",
    "featured_teams.json",
]


def load_json(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"{filename} không chứa JSON array")

    return data


def check_duplicates(data, field):
    values = [
        str(item.get(field)).strip()
        for item in data
        if item.get(field) is not None
    ]

    return {
        value: count
        for value, count in Counter(values).items()
        if count > 1
    }


def main():
    print("=" * 60)
    print("POKEFORGE DATASET PRECHECK")
    print("=" * 60)

    datasets = {}

    for filename in FILES:
        data = load_json(filename)
        datasets[filename] = data
        print(f"[OK] {filename}: {len(data)} records")

    print("\n--- POKEMON CHECK ---")

    pokemon = datasets["pokemon.json"]

    duplicate_ids = check_duplicates(pokemon, "national_id")
    duplicate_names = check_duplicates(pokemon, "name")

    print(f"Duplicate national_id: {len(duplicate_ids)}")
    print(f"Duplicate name: {len(duplicate_names)}")

    if duplicate_ids:
        for value, count in duplicate_ids.items():
            print(f"  national_id={value}: {count} records")

    print("\n--- FEATURED TEAM CHECK ---")

    teams = datasets["featured_teams.json"]
    duplicate_codes = check_duplicates(teams, "rental_code")

    print(f"Duplicate rental_code: {len(duplicate_codes)}")

    if duplicate_codes:
        for value, count in duplicate_codes.items():
            print(f"  rental_code={value}: {count} records")

    print("\n--- NUMERIC FIELD CHECK ---")

    numeric_fields = {
        "moves.json": ["power", "accuracy", "pp", "priority"],
        "items.json": ["vp"],
    }

    for filename, fields in numeric_fields.items():
        invalid = []

        for index, item in enumerate(datasets[filename]):
            for field in fields:
                value = item.get(field)

                if value is None or str(value).strip() in ("", "—", "∞"):
                    continue

                try:
                    int(str(value).replace("+", "").strip())
                except ValueError:
                    invalid.append((index, field, value))

        print(f"{filename}: {len(invalid)} invalid numeric values")

        for index, field, value in invalid[:10]:
            print(f"  Record {index}: {field}={value!r}")

    print("\n--- SUMMARY ---")

    if duplicate_ids:
        print("[WARNING] Duplicate national_id cần xử lý trước khi import.")
    else:
        print("[OK] national_id không bị trùng.")

    if duplicate_codes:
        print("[WARNING] Duplicate rental_code cần xử lý.")
    else:
        print("[OK] rental_code không bị trùng.")

    print("\nPrecheck completed.")


if __name__ == "__main__":
    main()
