from app.extensions import db
from app.models import FeaturedTeam


def import_featured_teams(records):
    success = 0

    for record in records:
        rental_code = str(record["rental_code"]).strip()

        team = FeaturedTeam.query.filter_by(
            rental_code=rental_code
        ).first()

        if team is None:
            team = FeaturedTeam(
                rental_code=rental_code
            )
            db.session.add(team)

        team.title = record["title"]
        team.author_links = record.get("author_links", [])
        team.image_alts = record.get("image_alts", [])
        team.raw_text = record.get("raw_text")
        team.source = "PokeChamp"

        success += 1

    db.session.flush()
    return success