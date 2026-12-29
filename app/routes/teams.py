from flask import Blueprint, jsonify, request, g

from app.auth.decorators import auth_required
from app.extensions import db
from app.models.game_data import Ability, Item, Move, Nature
from app.models.pokemon import Pokemon, Type
from app.models.team import (
    Team,
    TeamPokemon,
    TeamPokemonEV,
    TeamPokemonIV,
    TeamPokemonMove,
)


teams_bp = Blueprint("teams", __name__)

STAT_KEYS = ("hp", "attack", "defense", "special_attack", "special_defense", "speed")


def _slugify(value):
    if not value:
        return None
    return (
        str(value)
        .strip()
        .lower()
        .replace("_", "-")
        .replace(" ", "-")
    )


def _norm_stat_key(key):
    return str(key or "").strip().lower().replace("-", "_")


def _serialize_member(member):
    evs = {k: 0 for k in STAT_KEYS}
    for row in member.evs or []:
        k = _norm_stat_key(row.stat_name)
        if k in evs:
            evs[k] = row.value

    ivs = {k: 31 for k in STAT_KEYS}
    for row in member.ivs or []:
        k = _norm_stat_key(row.stat_name)
        if k in ivs:
            ivs[k] = row.value

    moves = [
        row.move.slug
        for row in sorted(list(member.moves or []), key=lambda m: m.slot)
        if row.move is not None
    ]

    return {
        "id": member.id,
        "slot": member.slot,
        "pokemon_id": member.pokemon_id,
        "national_id": member.pokemon.national_id if member.pokemon else None,
        "pokemon_slug": member.pokemon.slug if member.pokemon else None,
        "nickname": member.nickname,
        "level": member.level or 50,
        "gender": member.gender,
        "item": member.item.slug if member.item else None,
        "nature": member.nature.name.lower() if member.nature else "hardy",
        "ability": member.ability.slug if member.ability else None,
        "tera_type": member.tera_type.slug if member.tera_type else None,
        "evs": evs,
        "ivs": ivs,
        "moves": moves,
    }


def _serialize_team(team):
    return {
        "id": team.id,
        "name": team.name,
        "description": team.description or "",
        "format": team.format or "level_50",
        "is_public": bool(team.is_public),
        "created_at": team.created_at.isoformat() if team.created_at else None,
        "updated_at": team.updated_at.isoformat() if team.updated_at else None,
        "members": [
            _serialize_member(m)
            for m in sorted(list(team.members or []), key=lambda m: m.slot)
        ],
    }


def _replace_members(team, raw_members):
    for existing in list(team.members):
        db.session.delete(existing)
    db.session.flush()

    used_slots = set()
    for idx, entry in enumerate(raw_members[:6], start=1):
        if not isinstance(entry, dict):
            continue

        pokemon = None
        pid = entry.get("pokemon_id")
        if isinstance(pid, int):
            pokemon = db.session.get(Pokemon, pid)
        if pokemon is None and entry.get("pokemon_slug"):
            pokemon = Pokemon.query.filter_by(slug=_slugify(entry["pokemon_slug"])).first()
        if pokemon is None:
            continue

        slot = entry.get("slot") or entry.get("position") or idx
        try:
            slot = int(slot)
        except (TypeError, ValueError):
            slot = idx
        if slot < 1 or slot > 6 or slot in used_slots:
            slot = next((s for s in range(1, 7) if s not in used_slots), None)
        if slot is None:
            break
        used_slots.add(slot)

        item_obj = None
        if entry.get("item"):
            item_obj = Item.query.filter_by(slug=_slugify(entry["item"])).first()

        nature_obj = None
        if entry.get("nature"):
            nature_name = str(entry["nature"]).strip().lower()
            nature_obj = Nature.query.filter(
                db.func.lower(Nature.name) == nature_name
            ).first()

        ability_obj = None
        if entry.get("ability"):
            ability_obj = Ability.query.filter_by(
                slug=_slugify(entry["ability"])
            ).first()

        tera_obj = None
        if entry.get("tera_type"):
            tera_obj = Type.query.filter_by(
                slug=_slugify(entry["tera_type"])
            ).first()

        level = entry.get("level", 50)
        try:
            level = max(1, min(100, int(level)))
        except (TypeError, ValueError):
            level = 50

        member = TeamPokemon(
            team_id=team.id,
            pokemon_id=pokemon.id,
            item_id=item_obj.id if item_obj else None,
            nature_id=nature_obj.id if nature_obj else None,
            ability_id=ability_obj.id if ability_obj else None,
            tera_type_id=tera_obj.id if tera_obj else None,
            nickname=str(entry.get("nickname"))[:100] if entry.get("nickname") else None,
            level=level,
            gender=str(entry.get("gender"))[:20] if entry.get("gender") else None,
            slot=slot,
        )
        db.session.add(member)
        db.session.flush()

        raw_evs = entry.get("evs") or {}
        if isinstance(raw_evs, dict):
            for k, v in raw_evs.items():
                sk = _norm_stat_key(k)
                if sk in STAT_KEYS:
                    try:
                        val = max(0, min(252, int(v)))
                    except (TypeError, ValueError):
                        val = 0
                    db.session.add(
                        TeamPokemonEV(team_pokemon_id=member.id, stat_name=sk, value=val)
                    )

        raw_ivs = entry.get("ivs") or {}
        if isinstance(raw_ivs, dict):
            for k, v in raw_ivs.items():
                sk = _norm_stat_key(k)
                if sk in STAT_KEYS:
                    try:
                        val = max(0, min(31, int(v)))
                    except (TypeError, ValueError):
                        val = 31
                    db.session.add(
                        TeamPokemonIV(team_pokemon_id=member.id, stat_name=sk, value=val)
                    )

        raw_moves = entry.get("moves") or []
        if isinstance(raw_moves, list):
            move_slot = 1
            for m_slug in raw_moves[:4]:
                move_obj = Move.query.filter_by(slug=_slugify(m_slug)).first()
                if move_obj is not None:
                    db.session.add(
                        TeamPokemonMove(
                            team_pokemon_id=member.id,
                            move_id=move_obj.id,
                            slot=move_slot,
                        )
                    )
                    move_slot += 1


@teams_bp.get("/teams")
@auth_required
def list_teams():
    teams = (
        Team.query
        .filter_by(user_id=g.current_user.id)
        .order_by(Team.updated_at.desc())
        .all()
    )
    return jsonify({
        "status": "success",
        "data": {
            "items": [_serialize_team(t) for t in teams],
        },
    }), 200


@teams_bp.post("/teams")
@auth_required
def create_team():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip() or "New Team"
    team = Team(
        user_id=g.current_user.id,
        name=name[:100],
        description=str(payload.get("description") or "").strip(),
        format=str(payload.get("format") or payload.get("ruleset") or "level_50")[:50],
        is_public=bool(payload.get("is_public", False)),
    )
    db.session.add(team)
    db.session.flush()

    if isinstance(payload.get("members"), list):
        _replace_members(team, payload["members"])

    db.session.commit()
    return jsonify({
        "status": "success",
        "data": _serialize_team(team),
    }), 201


@teams_bp.get("/teams/<int:team_id>")
@auth_required
def get_team(team_id):
    team = Team.query.filter_by(id=team_id, user_id=g.current_user.id).first()
    if team is None:
        return jsonify({"status": "error", "message": "Team not found"}), 404
    return jsonify({
        "status": "success",
        "data": _serialize_team(team),
    }), 200


@teams_bp.put("/teams/<int:team_id>")
@auth_required
def update_team(team_id):
    team = Team.query.filter_by(id=team_id, user_id=g.current_user.id).first()
    if team is None:
        return jsonify({"status": "error", "message": "Team not found"}), 404

    payload = request.get_json(silent=True) or {}
    if "name" in payload:
        name = str(payload.get("name") or "").strip()
        if name:
            team.name = name[:100]
    if "description" in payload:
        team.description = str(payload.get("description") or "").strip()
    if "format" in payload or "ruleset" in payload:
        team.format = str(
            payload.get("format") or payload.get("ruleset") or team.format
        )[:50]
    if "is_public" in payload:
        team.is_public = bool(payload.get("is_public"))

    if isinstance(payload.get("members"), list):
        _replace_members(team, payload["members"])

    db.session.commit()
    return jsonify({
        "status": "success",
        "data": _serialize_team(team),
    }), 200


@teams_bp.delete("/teams/<int:team_id>")
@auth_required
def delete_team(team_id):
    team = Team.query.filter_by(id=team_id, user_id=g.current_user.id).first()
    if team is None:
        return jsonify({"status": "error", "message": "Team not found"}), 404

    db.session.delete(team)
    db.session.commit()
    return jsonify({
        "status": "success",
        "message": "Team deleted",
    }), 200
