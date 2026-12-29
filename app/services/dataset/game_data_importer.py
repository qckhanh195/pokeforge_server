from app.extensions import db
from app.models import Ability, Move, Item, Type

from app.services.dataset.normalizers import (
    normalize_slug,
    normalize_text,
    normalize_integer,
    normalize_priority,
)


def import_abilities(records):
    success = 0

    for record in records:
        name = str(record["name"]).strip()
        slug = normalize_slug(name)

        ability = Ability.query.filter_by(name=name).first()

        if ability is None:
            ability = Ability(
                name=name,
                slug=slug,
            )
            db.session.add(ability)

        ability.slug = slug
        ability.description = record.get("description")
        ability.pokemon_count = normalize_integer(
            record.get("pokemon_count")
        )

        success += 1

    db.session.flush()
    return success


def import_moves(records):
    success = 0

    for record in records:
        name = str(record["name"]).strip()
        slug = normalize_slug(name)

        move = Move.query.filter_by(slug=slug).first()

        if move is None:
            move = Move(
                name=name,
                slug=slug,
            )
            db.session.add(move)

        type_name = normalize_text(record.get("type"))
        move_type = None

        if type_name:
            type_slug = normalize_slug(type_name)
            move_type = Type.query.filter_by(
                slug=type_slug
            ).first()

            if move_type is None:
                move_type = Type(
                    name=type_name,
                    slug=type_slug,
                )
                db.session.add(move_type)
                db.session.flush()

        move.name = name
        move.type_id = move_type.id if move_type else None
        move.category = normalize_text(record.get("category"))
        move.target = normalize_text(record.get("target"))
        move.power = normalize_integer(record.get("power"))
        move.accuracy = normalize_integer(record.get("accuracy"))
        move.pp = normalize_integer(record.get("pp"))
        move.priority = normalize_priority(record.get("priority"))

        # Giữ nguyên mô tả gốc
        move.description = record.get("description")

        success += 1

    db.session.flush()
    return success


def import_items(records):
    success = 0

    for record in records:
        name = str(record["name"]).strip()
        slug = normalize_slug(name)

        item = Item.query.filter_by(slug=slug).first()

        if item is None:
            item = Item(
                name=name,
                slug=slug,
            )
            db.session.add(item)

        item.name = name
        item.slug = slug
        item.category = normalize_text(record.get("category"))
        item.vp = normalize_integer(record.get("vp"))
        item.description = record.get("description")

        success += 1

    db.session.flush()
    return success