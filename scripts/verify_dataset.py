import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from app import create_app
from app.extensions import db
from app.models import (
    Pokemon,
    Type,
    PokemonStat,
    Ability,
    Move,
    Item,
    FeaturedTeam,
    ImportJob,
)

app = create_app()

with app.app_context():
    print("=" * 55)
    print("POKEFORGE DATABASE VERIFICATION")
    print("=" * 55)

    models = {
        "Pokemon": Pokemon,
        "Types": Type,
        "Pokemon Stats": PokemonStat,
        "Abilities": Ability,
        "Moves": Move,
        "Items": Item,
        "Featured Teams": FeaturedTeam,
        "Import Jobs": ImportJob,
    }

    for name, model in models.items():
        count = db.session.query(model).count()
        print(f"{name:<20}: {count}")

    print("\nDUPLICATE CHECK")
    duplicate_ids = (
        db.session.query(Pokemon.national_id)
        .group_by(Pokemon.national_id)
        .having(db.func.count(Pokemon.id) > 1)
        .count()
    )

    print(f"National ID groups with multiple forms: {duplicate_ids}")

    print("\nLATEST IMPORT JOB")

    latest_job = (
        ImportJob.query
        .order_by(ImportJob.id.desc())
        .first()
    )

    if latest_job:
        print(f"Status: {latest_job.status}")
        print(f"Total: {latest_job.total_records}")
        print(f"Success: {latest_job.success_records}")
        print(f"Failed: {latest_job.failed_records}")
        