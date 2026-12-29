from sqlalchemy import or_

from app.extensions import db
from app.models import Pokemon, PokemonType, Type


class PokemonRepository:

    @staticmethod
    def get_all(
        page=1,
        per_page=20,
        search=None,
        type_name=None,
        legendary=None,
        mythical=None,
        sort="national_id",
        order="asc",
    ):
        query = db.session.query(Pokemon)

        # Search theo tên hoặc National ID
        if search:
            search = search.strip()

            conditions = [
                Pokemon.name.ilike(f"%{search}%")
            ]

            if search.isdigit():
                conditions.append(
                    Pokemon.national_id == int(search)
                )

            query = query.filter(or_(*conditions))

        # Filter theo Type (dùng subquery để tránh DISTINCT trên cột JSON ở PostgreSQL)
        if type_name:
            type_slug = type_name.strip().lower()
            matching_ids = (
                db.session.query(PokemonType.pokemon_id)
                .join(Type, PokemonType.type_id == Type.id)
                .filter(Type.slug == type_slug)
            )
            query = query.filter(Pokemon.id.in_(matching_ids))

        # Filter Legendary
        if legendary is not None:
            query = query.filter(
                Pokemon.is_legendary == legendary
            )

        # Filter Mythical
        if mythical is not None:
            query = query.filter(
                Pokemon.is_mythical == mythical
            )

        # Sorting
        sort_columns = {
            "national_id": Pokemon.national_id,
            "name": Pokemon.name,
            "weight": Pokemon.weight,
            "height": Pokemon.height,
        }

        sort_column = sort_columns.get(
            sort,
            Pokemon.national_id,
        )

        if order == "desc":
            query = query.order_by(sort_column.desc(), Pokemon.id.desc())
        else:
            query = query.order_by(sort_column.asc(), Pokemon.id.asc())

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_by_id(pokemon_id):
        return db.session.get(Pokemon, pokemon_id)

    @staticmethod
    def get_types(pokemon_id):
        return (
            PokemonType.query
            .filter_by(pokemon_id=pokemon_id)
            .order_by(PokemonType.slot.asc())
            .all()
        )

    @staticmethod
    def get_stats(pokemon_id):
        from app.models import PokemonStat

        return (
            PokemonStat.query
            .filter_by(pokemon_id=pokemon_id)
            .all()
        )