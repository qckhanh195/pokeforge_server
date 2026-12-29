from sqlalchemy import or_

from app.models import FeaturedTeam


class FeaturedTeamRepository:

    @staticmethod
    def get_all(
        page=1,
        per_page=20,
        search=None,
        sort="title",
        order="asc",
    ):
        query = FeaturedTeam.query

        if search:
            keyword = f"%{search.strip()}%"

            query = query.filter(
                or_(
                    FeaturedTeam.title.ilike(keyword),
                    FeaturedTeam.rental_code.ilike(keyword),
                )
            )

        sort_columns = {
            "title": FeaturedTeam.title,
            "created_at": FeaturedTeam.created_at,
            "id": FeaturedTeam.id,
        }

        column = sort_columns.get(
            sort,
            FeaturedTeam.title,
        )

        if order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_by_id(team_id):
        return FeaturedTeam.query.filter_by(id=team_id).first()

    @staticmethod
    def get_by_code(rental_code):
        return FeaturedTeam.query.filter_by(
            rental_code=rental_code.strip()
        ).first()