
import csv
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path(r"D:\PythonClaw\Pokemon\pokechamp_data")


def inspect_json(path: Path):
    print("\n" + "=" * 75)
    print(f"JSON: {path.name}")
    print("=" * 75)

    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    print(f"Root type: {type(data).__name__}")

    if isinstance(data, list):
        print(f"Total records: {len(data)}")

        if data and isinstance(data[0], dict):
            print("Fields:", list(data[0].keys()))

            field_types = {}
            for key in data[0]:
                values = [item.get(key) for item in data if isinstance(item, dict)]
                types = Counter(type(value).__name__ for value in values)
                field_types[key] = dict(types)

            print("\nField types:")
            print(json.dumps(field_types, ensure_ascii=False, indent=2))

        print("\nFirst 2 records:")
        print(json.dumps(data[:2], ensure_ascii=False, indent=2)[:12000])

    elif isinstance(data, dict):
        print("Top-level keys:", list(data.keys()))
        print("\nSample:")
        print(json.dumps(data, ensure_ascii=False, indent=2)[:12000])

    else:
        print("Value:", repr(data)[:2000])


def inspect_csv(path: Path):
    print("\n" + "=" * 75)
    print(f"CSV: {path.name}")
    print("=" * 75)

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    print(f"Total records: {len(rows)}")
    print("Columns:", reader.fieldnames)

    print("\nFirst 2 records:")
    print(json.dumps(rows[:2], ensure_ascii=False, indent=2)[:8000])


def main():
    if not DATA_DIR.exists():
        print(f"Dataset directory not found: {DATA_DIR}")
        return

    print("POKEFORGE DATASET INSPECTOR")
    print(f"Dataset: {DATA_DIR}")

    for name in ["pokemon", "abilities", "moves", "items", "featured_teams"]:
        json_path = DATA_DIR / f"{name}.json"
        csv_path = DATA_DIR / f"{name}.csv"

        if json_path.exists():
            inspect_json(json_path)
        else:
            print(f"\nMissing JSON: {json_path.name}")

        if csv_path.exists():
            inspect_csv(csv_path)
        else:
            print(f"\nMissing CSV: {csv_path.name}")


if __name__ == "__main__":
    main()
