from flask import Blueprint, jsonify, request

from app.models import Type, Ability, Move, Item, Nature

from app.services.game_data_service import (
    get_types,
    get_abilities,
    get_moves,
    get_items,
    get_natures,
    get_detail,
    serialize_type,
    serialize_ability,
    serialize_move,
    serialize_item,
    serialize_nature,
)


game_data_bp = Blueprint("game_data", __name__)


def get_common_params():
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = request.args.get("per_page", 20, type=int)
    per_page = min(max(per_page, 1), 100)

    order = request.args.get("order", "asc").lower()

    if order not in ("asc", "desc"):
        raise ValueError("order must be asc or desc")

    return {
        "page": page,
        "per_page": per_page,
        "search": request.args.get("search"),
        "sort": request.args.get("sort", "name"),
        "order": order,
    }


def list_response(callback, **kwargs):
    try:
        if kwargs.get("order") not in ("asc", "desc"):
            return jsonify({
                "status": "error",
                "message": "order must be asc or desc",
            }), 400

        result = callback(**kwargs)

        return jsonify({
            "status": "success",
            "data": result,
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve data",
        }), 500


def detail_response(model, record_id, serializer):
    try:
        result = get_detail(model, record_id, serializer)

        if result is None:
            return jsonify({
                "status": "error",
                "message": "Record not found",
            }), 404

        return jsonify({
            "status": "success",
            "data": result,
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve data",
        }), 500


# TYPES

@game_data_bp.get("/types")
def type_list():
    return list_response(
        get_types,
        **get_common_params(),
    )


@game_data_bp.get("/types/<int:record_id>")
def type_detail(record_id):
    return detail_response(
        Type,
        record_id,
        serialize_type,
    )


# ABILITIES

@game_data_bp.get("/abilities")
def ability_list():
    return list_response(
        get_abilities,
        **get_common_params(),
    )


@game_data_bp.get("/abilities/<int:record_id>")
def ability_detail(record_id):
    return detail_response(
        Ability,
        record_id,
        serialize_ability,
    )


# MOVES

@game_data_bp.get("/moves")
def move_list():
    try:
        params = get_common_params()
        params["type_name"] = request.args.get("type")
        params["category"] = request.args.get("category")

        return list_response(
            get_moves,
            **params,
        )

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error),
        }), 400


@game_data_bp.get("/moves/<int:record_id>")
def move_detail(record_id):
    return detail_response(
        Move,
        record_id,
        serialize_move,
    )


# ITEMS

@game_data_bp.get("/items")
def item_list():
    params = get_common_params()
    params["category"] = request.args.get("category")

    return list_response(
        get_items,
        **params,
    )


@game_data_bp.get("/items/<int:record_id>")
def item_detail(record_id):
    return detail_response(
        Item,
        record_id,
        serialize_item,
    )


# NATURES

@game_data_bp.get("/natures")
def nature_list():
    return list_response(
        get_natures,
        **get_common_params(),
    )


@game_data_bp.get("/natures/<int:record_id>")
def nature_detail(record_id):
    return detail_response(
        Nature,
        record_id,
        serialize_nature,
    )