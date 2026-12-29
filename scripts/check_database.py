
import sys
from pathlib import Path

# Thêm thư mục gốc dự án vào Python path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from sqlalchemy import inspect, text
from app import create_app
from app.extensions import db


app = create_app()

with app.app_context():
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()

    print("\n========== POKEFORGE DATABASE ==========\n")

    for table in tables:
        count = db.session.execute(
            text(f'SELECT COUNT(*) FROM "{table}"')
        ).scalar()

        print(f"{table:<30} {count} records")

    print("\n========================================")
    print(f"Total tables: {len(tables)}")
    print(f"Database: {db.engine.url.database}")
