from flask import Blueprint, jsonify, g

from app.auth.decorators import auth_required
from app.extensions import db
from app.models.pokemon import Pokemon
from app.models.user import Favorite


favorites_bp = Blueprint("favorites", __name__)


@favorites_bp.get("/favorites")
@auth_required
def list_favorites():
    items = (
        Favorite.query
        .filter_by(user_id=g.current_user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return jsonify({
        "status": "success",
        "data": {
            "items": [
                {
                    "id": fav.id,
                    "pokemon_id": fav.pokemon_id,
                    "national_id": fav.pokemon.national_id if fav.pokemon else None,
                    "slug": fav.pokemon.slug if fav.pokemon else None,
                    "created_at": fav.created_at.isoformat() if fav.created_at else None,
                }
                for fav in items
            ],
            "pokemon_ids": [fav.pokemon_id for fav in items],
        },
    }), 200


@favorites_bp.post("/favorites/<int:pokemon_id>")
@auth_required
def add_favorite(pokemon_id):
    pokemon = db.session.get(Pokemon, pokemon_id)
    if pokemon is None:
        return jsonify({
            "status": "error",
            "message": "Pokémon not found",
        }), 404

    existing = Favorite.query.filter_by(
        user_id=g.current_user.id,
        pokemon_id=pokemon_id,
    ).first()
    if existing is None:
        db.session.add(
            Favorite(user_id=g.current_user.id, pokemon_id=pokemon_id)
        )
        db.session.commit()

    return jsonify({
        "status": "success",
        "data": {"pokemon_id": pokemon_id, "is_favorite": True},
    }), 201 if existing is None else 200


@favorites_bp.delete("/favorites/<int:pokemon_id>")
@auth_required
def remove_favorite(pokemon_id):
    existing = Favorite.query.filter_by(
        user_id=g.current_user.id,
        pokemon_id=pokemon_id,
    ).first()
    if existing is not None:
        db.session.delete(existing)
        db.session.commit()

    return jsonify({
        "status": "success",
        "data": {"pokemon_id": pokemon_id, "is_favorite": False},
    }), 200
