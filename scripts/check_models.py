
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from sqlalchemy import inspect
from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    inspector = inspect(db.engine)

    print("POKEFORGE DATABASE TABLES")
    print("=" * 50)

    for table_name in sorted(inspector.get_table_names()):
        print(f"\n[{table_name}]")

        for column in inspector.get_columns(table_name):
            print(f"  - {column['name']}: {column['type']}")

    print("\nModel registration successful.")
