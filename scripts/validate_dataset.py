
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(r"D:\PythonClaw\Pokemon\pokechamp_data")

FILES = {
    "pokemon": "pokemon.json",
    "abilities": "abilities.json",
    "moves": "moves.json",
    "items": "items.json",
    "featured_teams": "featured_teams.json",
}


def load_json(filename):
    path = DATA_DIR / filename

    if not path.exists():
        print(f"[ERROR] Missing file: {filename}")
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print(f"[ERROR] {filename}: Root data is not a list")
            return []

        return data

    except Exception as error:
        print(f"[ERROR] Cannot read {filename}: {error}")
        return []


def validate_dataset(name, filename):
    print(f"\n{'=' * 60}")
    print(f"DATASET: {name.upper()}")
    print("=" * 60)

    records = load_json(filename)

    if not records:
        print("No records found.")
        return

    print(f"Total records: {len(records)}")

    # Kiểm tra các key
    all_keys = set()
    for record in records:
        if isinstance(record, dict):
            all_keys.update(record.keys())

    print(f"Fields: {sorted(all_keys)}")

    # Kiểm tra số lượng field trên mỗi record
    field_counts = Counter(
        len(record)
        for record in records
        if isinstance(record, dict)
    )

    print(f"Field count distribution: {dict(field_counts)}")

    # Kiểm tra dữ liệu thiếu
    missing = Counter()

    for record in records:
        if not isinstance(record, dict):
            continue

        for key in all_keys:
            value = record.get(key)

            if value is None or value == "":
                missing[key] += 1

    print("\nMissing values:")
    for key, count in sorted(missing.items()):
        print(f"  {key}: {count}/{len(records)}")

    # Hiển thị 2 record mẫu
    print("\nSample records:")
    for record in records[:2]:
        print(json.dumps(record, ensure_ascii=False, indent=2))


def main():
    print("POKEFORGE DATASET VALIDATION")

    for name, filename in FILES.items():
        validate_dataset(name, filename)

    print("\nValidation completed.")


if __name__ == "__main__":
    main()
