import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from app import create_app
from app.services.dataset import run_dataset_import


app = create_app()

with app.app_context():
    print("=" * 60)
    print("POKEFORGE DATASET IMPORT")
    print("=" * 60)

    try:
        result = run_dataset_import()

        print("\nIMPORT COMPLETED")
        print("-" * 60)

        print(f"Status: {result['status']}")
        print(f"Total: {result['total_records']}")
        print(f"Success: {result['success_records']}")
        print(f"Failed: {result['failed_records']}")

        print("\nDETAILS")

        for entity, count in result["details"].items():
            print(f"{entity}: {count}")

    except Exception as error:
        print("\nIMPORT FAILED")
        print(str(error))
        raise SystemExit(1)