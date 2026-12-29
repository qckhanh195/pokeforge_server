from sqlalchemy import or_

from app.extensions import db
from app.models import Type, Ability, Move, Item, Nature


class GameDataRepository:

    @staticmethod
    def get_types(page=1, per_page=20, search=None, sort="name", order="asc"):
        query = Type.query

        if search:
            query = query.filter(
                Type.name.ilike(f"%{search.strip()}%")
            )

        columns = {
            "name": Type.name,
            "id": Type.id,
        }

        column = columns.get(sort, Type.name)
        query = query.order_by(
            column.desc() if order == "desc" else column.asc()
        )

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_abilities(page=1, per_page=20, search=None, sort="name", order="asc"):
        query = Ability.query

        if search:
            query = query.filter(
                Ability.name.ilike(f"%{search.strip()}%")
            )

        columns = {
            "name": Ability.name,
            "pokemon_count": Ability.pokemon_count,
            "id": Ability.id,
        }

        column = columns.get(sort, Ability.name)
        query = query.order_by(
            column.desc() if order == "desc" else column.asc()
        )

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_moves(
        page=1,
        per_page=20,
        search=None,
        type_name=None,
        category=None,
        sort="name",
        order="asc",
    ):
        query = Move.query

        if search:
            query = query.filter(
                Move.name.ilike(f"%{search.strip()}%")
            )

        if type_name:
            query = query.join(Type).filter(
                Type.slug == type_name.lower()
            )

        if category:
            query = query.filter(
                Move.category.ilike(category.strip())
            )

        columns = {
            "name": Move.name,
            "power": Move.power,
            "accuracy": Move.accuracy,
            "pp": Move.pp,
            "priority": Move.priority,
            "id": Move.id,
        }

        column = columns.get(sort, Move.name)
        query = query.order_by(
            column.desc() if order == "desc" else column.asc()
        )

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_items(
        page=1,
        per_page=20,
        search=None,
        category=None,
        sort="name",
        order="asc",
    ):
        query = Item.query

        if search:
            query = query.filter(
                Item.name.ilike(f"%{search.strip()}%")
            )

        if category:
            query = query.filter(
                Item.category.ilike(f"%{category.strip()}%")
            )

        columns = {
            "name": Item.name,
            "category": Item.category,
            "vp": Item.vp,
            "id": Item.id,
        }

        column = columns.get(sort, Item.name)
        query = query.order_by(
            column.desc() if order == "desc" else column.asc()
        )

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_natures(page=1, per_page=20, search=None, sort="name", order="asc"):
        query = Nature.query

        if search:
            query = query.filter(
                Nature.name.ilike(f"%{search.strip()}%")
            )

        columns = {
            "name": Nature.name,
            "id": Nature.id,
        }

        column = columns.get(sort, Nature.name)
        query = query.order_by(
            column.desc() if order == "desc" else column.asc()
        )

        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

    @staticmethod
    def get_by_id(model, record_id):
        return db.session.get(model, record_id)