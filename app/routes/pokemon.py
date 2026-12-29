
from flask import Blueprint, jsonify, request, current_app

from app.services.pokemon_service import (
    get_pokemon_list,
    get_pokemon_detail,
)


pokemon_bp = Blueprint("pokemon", __name__)


def parse_boolean(value):
    if value is None:
        return None

    value = value.lower()

    if value in ("true", "1", "yes"):
        return True

    if value in ("false", "0", "no"):
        return False

    return None


@pokemon_bp.get("/pokemon")
def pokemon_list():
    try:
        page = max(request.args.get("page", 1, type=int), 1)

        per_page = request.args.get("per_page", 20, type=int)
        per_page = min(max(per_page, 1), 100)

        search = request.args.get("search")
        type_name = request.args.get("type")

        legendary_raw = request.args.get("legendary")
        mythical_raw = request.args.get("mythical")

        legendary = parse_boolean(legendary_raw)
        mythical = parse_boolean(mythical_raw)

        sort = request.args.get("sort", "national_id")
        order = request.args.get("order", "asc").lower()

        if order not in ("asc", "desc"):
            return jsonify({
                "status": "error",
                "message": "order must be asc or desc",
            }), 400

        if legendary_raw is not None and legendary is None:
            return jsonify({
                "status": "error",
                "message": "Invalid legendary value",
            }), 400

        if mythical_raw is not None and mythical is None:
            return jsonify({
                "status": "error",
                "message": "Invalid mythical value",
            }), 400

        result = get_pokemon_list(
            page=page,
            per_page=per_page,
            search=search,
            type_name=type_name,
            legendary=legendary,
            mythical=mythical,
            sort=sort,
            order=order,
        )

        return jsonify({
            "status": "success",
            "data": result,
        }), 200

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve Pokémon list"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve Pokémon",
        }), 500


@pokemon_bp.get("/pokemon/slug/<string:slug>")
def pokemon_detail_by_slug(slug):
    try:
        from app.models import Pokemon
        from app.services.pokemon_service import serialize_pokemon

        pokemon = Pokemon.query.filter_by(slug=slug.strip().lower()).first()
        if pokemon is None:
            return jsonify({
                "status": "error",
                "message": "Pokémon not found",
            }), 404

        return jsonify({
            "status": "success",
            "data": serialize_pokemon(pokemon),
        }), 200

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve Pokémon by slug: %s",
            slug
        )
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve Pokémon",
        }), 500


@pokemon_bp.get("/pokemon/<int:pokemon_id>")
def pokemon_detail(pokemon_id):
    try:
        pokemon = get_pokemon_detail(pokemon_id)

        if pokemon is None:
            return jsonify({
                "status": "error",
                "message": "Pokémon not found",
            }), 404

        return jsonify({
            "status": "success",
            "data": pokemon,
        }), 200

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve Pokémon detail: %s",
            pokemon_id
        )

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve Pokémon",
        }), 500
