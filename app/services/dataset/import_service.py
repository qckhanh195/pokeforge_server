from app.extensions import db
from app.models import ImportJob

from app.services.dataset.loader import load_all_datasets

from app.services.dataset.pokemon_importer import import_pokemon
from app.services.dataset.game_data_importer import (
    import_abilities,
    import_moves,
    import_items,
)
from app.services.dataset.featured_team_importer import (
    import_featured_teams,
)


def run_dataset_import():
    datasets = load_all_datasets()

    total_records = sum(
        len(records) for records in datasets.values()
    )

    job = ImportJob(
        file_name="pokechamp_data",
        file_type="json",
        entity_type="all",
        status="running",
        total_records=total_records,
        success_records=0,
        failed_records=0,
    )

    db.session.add(job)
    db.session.commit()

    try:
        results = {}

        # Các importer chạy trong cùng một transaction.
        results["pokemon"] = import_pokemon(
            datasets["pokemon"]
        )

        results["abilities"] = import_abilities(
            datasets["abilities"]
        )

        results["moves"] = import_moves(
            datasets["moves"]
        )

        results["items"] = import_items(
            datasets["items"]
        )

        results["featured_teams"] = import_featured_teams(
            datasets["featured_teams"]
        )

        success_records = sum(results.values())

        job.status = "success"
        job.success_records = success_records
        job.failed_records = total_records - success_records
        job.error_message = None

        db.session.commit()

        return {
            "status": "success",
            "total_records": total_records,
            "success_records": success_records,
            "failed_records": total_records - success_records,
            "details": results,
        }

    except Exception as error:
        db.session.rollback()

        failed_job = db.session.get(ImportJob, job.id)

        if failed_job:
            failed_job.status = "failed"
            failed_job.success_records = 0
            failed_job.failed_records = total_records
            failed_job.error_message = str(error)
            db.session.commit()

        raise