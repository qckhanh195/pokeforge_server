from app.models import Type, Ability, Move, Item, Nature
from app.repositories.game_data_repository import GameDataRepository


def serialize_type(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "color": item.color,
    }


def serialize_ability(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "description": item.description,
        "pokemon_count": item.pokemon_count,
    }


def serialize_move(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "type": serialize_type(item.type) if item.type else None,
        "category": item.category,
        "target": item.target,
        "power": item.power,
        "accuracy": item.accuracy,
        "pp": item.pp,
        "priority": item.priority,
        "description": item.description,
    }


def serialize_item(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "category": item.category,
        "vp": item.vp,
        "description": item.description,
        "image_url": item.image_url,
    }


def serialize_nature(item):
    return {
        "id": item.id,
        "name": item.name,
        "slug": item.name.lower(),
        "increased_stat": item.increased_stat,
        "decreased_stat": item.decreased_stat,
    }


def serialize_pagination(pagination, serializer):
    return {
        "items": [
            serializer(item)
            for item in pagination.items
        ],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }


def get_types(**kwargs):
    pagination = GameDataRepository.get_types(**kwargs)
    return serialize_pagination(pagination, serialize_type)


def get_abilities(**kwargs):
    pagination = GameDataRepository.get_abilities(**kwargs)
    return serialize_pagination(pagination, serialize_ability)


def get_moves(**kwargs):
    pagination = GameDataRepository.get_moves(**kwargs)
    return serialize_pagination(pagination, serialize_move)


def get_items(**kwargs):
    pagination = GameDataRepository.get_items(**kwargs)
    return serialize_pagination(pagination, serialize_item)


def get_natures(**kwargs):
    pagination = GameDataRepository.get_natures(**kwargs)
    return serialize_pagination(pagination, serialize_nature)


def get_detail(model, record_id, serializer):
    item = GameDataRepository.get_by_id(model, record_id)

    if item is None:
        return None

    return serializer(item)