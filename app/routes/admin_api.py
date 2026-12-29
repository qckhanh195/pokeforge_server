import re
from flask import Blueprint, jsonify, request, g, current_app
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.auth.decorators import admin_required
from app.auth.service import serialize_user
from app.models import (
    Pokemon,
    PokemonType,
    PokemonStat,
    Type,
    Ability,
    Move,
    Item,
    Nature,
    User,
    Team,
    FeaturedTeam,
    ImportJob,
    AuditLog,
)
from app.services.pokemon_service import serialize_pokemon
from app.services.game_data_service import (
    serialize_move,
    serialize_ability,
    serialize_item,
)
from app.services.featured_team_service import serialize_featured_team

admin_api_bp = Blueprint("admin_api", __name__)


def slugify(text):
    value = str(text or "").strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "item"


def log_audit(action, entity_type, entity_id=None, description=None):
    try:
        user_id = g.current_user.id if hasattr(g, "current_user") and g.current_user else None
        db.session.add(
            AuditLog(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                description=description,
            )
        )
    except Exception:
        current_app.logger.warning("Failed to stage audit log entry")


def parse_opt_int(val):
    if val is None or val == "":
        return None
    return int(val)


def parse_opt_float(val):
    if val is None or val == "":
        return None
    return float(val)


def json_error(message, status=400):
    return jsonify({"status": "error", "message": message}), status


# =========================================================================
# Dashboard Stats & Audit Logs
# =========================================================================

@admin_api_bp.get("/dashboard/stats")
@admin_required
def dashboard_stats():
    """Return statistics for the admin dashboard."""
    try:
        stats = {
            "dataset": {
                "pokemon": Pokemon.query.count(),
                "types": Type.query.count(),
                "abilities": Ability.query.count(),
                "moves": Move.query.count(),
                "items": Item.query.count(),
                "natures": Nature.query.count(),
            },
            "users": {
                "total": User.query.count(),
                "admins": User.query.filter_by(role="admin").count(),
                "regular_users": User.query.filter_by(role="user").count(),
                "active": User.query.filter_by(is_active=True).count(),
                "inactive": User.query.filter_by(is_active=False).count(),
            },
            "teams": {
                "total": Team.query.count(),
                "featured": FeaturedTeam.query.count(),
            },
            "system": {
                "import_jobs": ImportJob.query.count(),
                "audit_logs": AuditLog.query.count(),
            },
        }
        return jsonify({
            "status": "success",
            "message": "Dashboard statistics retrieved successfully",
            "data": stats,
        }), 200
    except Exception:
        current_app.logger.exception("Unable to retrieve dashboard statistics")
        return json_error("Unable to retrieve dashboard statistics", 500)


@admin_api_bp.get("/audit-logs")
@admin_required
def list_audit_logs():
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 15, type=int), 1), 100)
    pagination = AuditLog.query.order_by(AuditLog.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    items = [
        {
            "id": log.id,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "description": log.description,
            "user_email": log.user.email if log.user else None,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in pagination.items
    ]
    return jsonify({
        "status": "success",
        "data": {
            "items": items,
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
    }), 200


# =========================================================================
# Users & Role Management
# =========================================================================

@admin_api_bp.get("/users")
@admin_required
def list_users():
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 20, type=int), 1), 100)
    search = (request.args.get("search") or "").strip()
    role = (request.args.get("role") or "").strip().lower()
    active_raw = (request.args.get("is_active") or "").strip().lower()

    query = User.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                User.email.ilike(pattern),
                User.display_name.ilike(pattern),
                User.firebase_uid.ilike(pattern),
            )
        )
    if role in ("admin", "user"):
        query = query.filter(User.role == role)
    if active_raw in ("true", "1"):
        query = query.filter(User.is_active.is_(True))
    elif active_raw in ("false", "0"):
        query = query.filter(User.is_active.is_(False))

    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "status": "success",
        "data": {
            "items": [serialize_user(u) for u in pagination.items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
    }), 200


@admin_api_bp.put("/users/<int:user_id>")
@admin_required
def update_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return json_error("Không tìm thấy người dùng", 404)

    payload = request.get_json(silent=True) or {}

    if "role" in payload:
        new_role = str(payload["role"]).strip().lower()
        if new_role not in ("admin", "user"):
            return json_error("Role phải là 'admin' hoặc 'user'", 400)
        if user.id == g.current_user.id and new_role != "admin":
            return json_error("Không thể tự hạ quyền admin của chính bạn", 400)
        user.role = new_role

    if "is_active" in payload:
        new_active = bool(payload["is_active"])
        if user.id == g.current_user.id and not new_active:
            return json_error("Không thể tự khoá tài khoản của chính bạn", 400)
        user.is_active = new_active

    if "display_name" in payload:
        name = str(payload["display_name"] or "").strip()
        user.display_name = name or None

    log_audit("update", "user", user.id, f"Cập nhật user {user.email} (role={user.role}, active={user.is_active})")
    db.session.commit()

    return jsonify({"status": "success", "data": serialize_user(user)}), 200


@admin_api_bp.delete("/users/<int:user_id>")
@admin_required
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return json_error("Không tìm thấy người dùng", 404)
    if user.id == g.current_user.id:
        return json_error("Không thể tự xoá tài khoản đang đăng nhập", 400)

    email = user.email
    db.session.delete(user)
    log_audit("delete", "user", user_id, f"Xoá user {email}")
    db.session.commit()

    return jsonify({"status": "success", "message": "Đã xoá người dùng"}), 200


# =========================================================================
# Pokemon CRUD
# =========================================================================

def _apply_pokemon_types(pokemon, types_input):
    if types_input is None:
        return
    if isinstance(types_input, str):
        names = [t.strip() for t in re.split(r"[,/]+", types_input) if t.strip()]
    elif isinstance(types_input, list):
        names = [str(t).strip() for t in types_input if str(t).strip()]
    else:
        return

    PokemonType.query.filter_by(pokemon_id=pokemon.id).delete(synchronize_session=False)
    seen = set()
    for slot, name in enumerate(names, start=1):
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        t_obj = Type.query.filter(db.func.lower(Type.name) == key).first()
        if t_obj is None:
            t_obj = Type(name=name.title(), slug=slugify(name))
            db.session.add(t_obj)
            db.session.flush()
        db.session.add(PokemonType(pokemon_id=pokemon.id, type_id=t_obj.id, slot=slot))


def _apply_pokemon_stats(pokemon, stats_input):
    if not isinstance(stats_input, dict):
        return
    existing = {s.stat_name: s for s in PokemonStat.query.filter_by(pokemon_id=pokemon.id).all()}
    for stat_name, raw_val in stats_input.items():
        if raw_val is None or raw_val == "":
            continue
        val = int(raw_val)
        if stat_name in existing:
            existing[stat_name].base_value = val
        else:
            db.session.add(PokemonStat(pokemon_id=pokemon.id, stat_name=stat_name, base_value=val))


@admin_api_bp.post("/pokemon")
@admin_required
def create_pokemon():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    if not name:
        return json_error("Tên Pokémon là bắt buộc", 400)

    try:
        national_id = int(payload.get("national_id") or 0)
    except (TypeError, ValueError):
        return json_error("National ID không hợp lệ", 400)

    slug = slugify(payload.get("slug") or name)
    if Pokemon.query.filter_by(slug=slug).first():
        slug = f"{slug}-{national_id or 'new'}"

    image_urls = payload.get("image_urls")
    if isinstance(image_urls, str):
        image_urls = [u.strip() for u in image_urls.splitlines() if u.strip()]
    elif not isinstance(image_urls, list):
        image_urls = []

    image_url = (payload.get("image_url") or "").strip() or (image_urls[0] if image_urls else None)
    if image_url and image_url not in image_urls:
        image_urls = [image_url] + image_urls

    pokemon = Pokemon(
        national_id=national_id,
        name=name,
        slug=slug,
        height=parse_opt_float(payload.get("height")),
        weight=parse_opt_float(payload.get("weight")),
        image_url=image_url,
        image_urls=image_urls,
        sprite_url=(payload.get("sprite_url") or "").strip() or None,
        is_legendary=bool(payload.get("is_legendary", False)),
        is_mythical=bool(payload.get("is_mythical", False)),
    )

    try:
        db.session.add(pokemon)
        db.session.flush()
        _apply_pokemon_types(pokemon, payload.get("types"))
        _apply_pokemon_stats(pokemon, payload.get("stats"))
        log_audit("create", "pokemon", pokemon.id, f"Thêm Pokémon {pokemon.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_pokemon(pokemon)}), 201
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug Pokémon đã tồn tại", 409)
    except Exception as exc:
        db.session.rollback()
        current_app.logger.exception("Create pokemon failed")
        return json_error(f"Không thể tạo Pokémon: {exc}", 400)


@admin_api_bp.put("/pokemon/<int:pokemon_id>")
@admin_required
def update_pokemon(pokemon_id):
    pokemon = db.session.get(Pokemon, pokemon_id)
    if pokemon is None:
        return json_error("Không tìm thấy Pokémon", 404)

    payload = request.get_json(silent=True) or {}
    try:
        if "name" in payload:
            name = str(payload["name"] or "").strip()
            if not name:
                return json_error("Tên Pokémon không được trống", 400)
            pokemon.name = name
        if "national_id" in payload:
            pokemon.national_id = int(payload["national_id"])
        if "slug" in payload and str(payload["slug"]).strip():
            pokemon.slug = slugify(payload["slug"])
        if "height" in payload:
            pokemon.height = parse_opt_float(payload["height"])
        if "weight" in payload:
            pokemon.weight = parse_opt_float(payload["weight"])
        if "sprite_url" in payload:
            pokemon.sprite_url = str(payload["sprite_url"] or "").strip() or None
        if "image_url" in payload:
            pokemon.image_url = str(payload["image_url"] or "").strip() or None
        if "image_urls" in payload:
            raw_urls = payload["image_urls"]
            if isinstance(raw_urls, str):
                pokemon.image_urls = [u.strip() for u in raw_urls.splitlines() if u.strip()]
            elif isinstance(raw_urls, list):
                pokemon.image_urls = [str(u).strip() for u in raw_urls if str(u).strip()]
            if not pokemon.image_url and pokemon.image_urls:
                pokemon.image_url = pokemon.image_urls[0]
        if "is_legendary" in payload:
            pokemon.is_legendary = bool(payload["is_legendary"])
        if "is_mythical" in payload:
            pokemon.is_mythical = bool(payload["is_mythical"])

        if "types" in payload:
            _apply_pokemon_types(pokemon, payload["types"])
        if "stats" in payload:
            _apply_pokemon_stats(pokemon, payload["stats"])

        log_audit("update", "pokemon", pokemon.id, f"Cập nhật Pokémon {pokemon.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_pokemon(pokemon)}), 200
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug Pokémon bị trùng", 409)
    except Exception as exc:
        db.session.rollback()
        return json_error(f"Không thể cập nhật Pokémon: {exc}", 400)


@admin_api_bp.delete("/pokemon/<int:pokemon_id>")
@admin_required
def delete_pokemon(pokemon_id):
    pokemon = db.session.get(Pokemon, pokemon_id)
    if pokemon is None:
        return json_error("Không tìm thấy Pokémon", 404)
    name = pokemon.name
    db.session.delete(pokemon)
    log_audit("delete", "pokemon", pokemon_id, f"Xoá Pokémon {name}")
    db.session.commit()
    return jsonify({"status": "success", "message": "Đã xoá Pokémon"}), 200


# =========================================================================
# Moves CRUD
# =========================================================================

@admin_api_bp.post("/moves")
@admin_required
def create_move():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    if not name:
        return json_error("Tên chiêu thức là bắt buộc", 400)

    type_id = None
    type_name = str(payload.get("type_name") or payload.get("type") or "").strip()
    if type_name:
        t_obj = Type.query.filter(db.func.lower(Type.name) == type_name.lower()).first()
        if t_obj:
            type_id = t_obj.id

    move = Move(
        name=name,
        slug=slugify(payload.get("slug") or name),
        type_id=type_id,
        category=str(payload.get("category") or "").strip() or None,
        target=str(payload.get("target") or "").strip() or None,
        power=parse_opt_int(payload.get("power")),
        accuracy=parse_opt_int(payload.get("accuracy")),
        pp=parse_opt_int(payload.get("pp")),
        priority=parse_opt_int(payload.get("priority")) or 0,
        description=str(payload.get("description") or "").strip() or None,
    )
    try:
        db.session.add(move)
        db.session.flush()
        log_audit("create", "move", move.id, f"Thêm Move {move.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_move(move)}), 201
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug chiêu thức đã tồn tại", 409)


@admin_api_bp.put("/moves/<int:move_id>")
@admin_required
def update_move(move_id):
    move = db.session.get(Move, move_id)
    if move is None:
        return json_error("Không tìm thấy chiêu thức", 404)

    payload = request.get_json(silent=True) or {}
    try:
        if "name" in payload:
            name = str(payload["name"] or "").strip()
            if not name:
                return json_error("Tên chiêu thức không được trống", 400)
            move.name = name
        if "slug" in payload and str(payload["slug"]).strip():
            move.slug = slugify(payload["slug"])
        if "type_name" in payload or "type" in payload:
            type_name = str(payload.get("type_name") or payload.get("type") or "").strip()
            if not type_name:
                move.type_id = None
            else:
                t_obj = Type.query.filter(db.func.lower(Type.name) == type_name.lower()).first()
                move.type_id = t_obj.id if t_obj else move.type_id
        if "category" in payload:
            move.category = str(payload["category"] or "").strip() or None
        if "target" in payload:
            move.target = str(payload["target"] or "").strip() or None
        if "power" in payload:
            move.power = parse_opt_int(payload["power"])
        if "accuracy" in payload:
            move.accuracy = parse_opt_int(payload["accuracy"])
        if "pp" in payload:
            move.pp = parse_opt_int(payload["pp"])
        if "priority" in payload:
            move.priority = parse_opt_int(payload["priority"]) or 0
        if "description" in payload:
            move.description = str(payload["description"] or "").strip() or None

        log_audit("update", "move", move.id, f"Cập nhật Move {move.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_move(move)}), 200
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug chiêu thức bị trùng", 409)


@admin_api_bp.delete("/moves/<int:move_id>")
@admin_required
def delete_move(move_id):
    move = db.session.get(Move, move_id)
    if move is None:
        return json_error("Không tìm thấy chiêu thức", 404)
    name = move.name
    db.session.delete(move)
    log_audit("delete", "move", move_id, f"Xoá Move {name}")
    db.session.commit()
    return jsonify({"status": "success", "message": "Đã xoá chiêu thức"}), 200


# =========================================================================
# Abilities CRUD
# =========================================================================

@admin_api_bp.post("/abilities")
@admin_required
def create_ability():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    if not name:
        return json_error("Tên đặc tính là bắt buộc", 400)

    ability = Ability(
        name=name,
        slug=slugify(payload.get("slug") or name),
        pokemon_count=parse_opt_int(payload.get("pokemon_count")),
        description=str(payload.get("description") or "").strip() or None,
    )
    try:
        db.session.add(ability)
        db.session.flush()
        log_audit("create", "ability", ability.id, f"Thêm Ability {ability.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_ability(ability)}), 201
    except IntegrityError:
        db.session.rollback()
        return json_error("Tên hoặc slug Ability đã tồn tại", 409)


@admin_api_bp.put("/abilities/<int:ability_id>")
@admin_required
def update_ability(ability_id):
    ability = db.session.get(Ability, ability_id)
    if ability is None:
        return json_error("Không tìm thấy Ability", 404)

    payload = request.get_json(silent=True) or {}
    try:
        if "name" in payload:
            name = str(payload["name"] or "").strip()
            if not name:
                return json_error("Tên Ability không được trống", 400)
            ability.name = name
        if "slug" in payload and str(payload["slug"]).strip():
            ability.slug = slugify(payload["slug"])
        if "pokemon_count" in payload:
            ability.pokemon_count = parse_opt_int(payload["pokemon_count"])
        if "description" in payload:
            ability.description = str(payload["description"] or "").strip() or None

        log_audit("update", "ability", ability.id, f"Cập nhật Ability {ability.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_ability(ability)}), 200
    except IntegrityError:
        db.session.rollback()
        return json_error("Tên hoặc slug Ability bị trùng", 409)


@admin_api_bp.delete("/abilities/<int:ability_id>")
@admin_required
def delete_ability(ability_id):
    ability = db.session.get(Ability, ability_id)
    if ability is None:
        return json_error("Không tìm thấy Ability", 404)
    name = ability.name
    db.session.delete(ability)
    log_audit("delete", "ability", ability_id, f"Xoá Ability {name}")
    db.session.commit()
    return jsonify({"status": "success", "message": "Đã xoá Ability"}), 200


# =========================================================================
# Items CRUD
# =========================================================================

@admin_api_bp.post("/items")
@admin_required
def create_item():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    if not name:
        return json_error("Tên vật phẩm là bắt buộc", 400)

    item = Item(
        name=name,
        slug=slugify(payload.get("slug") or name),
        category=str(payload.get("category") or "").strip() or None,
        vp=parse_opt_int(payload.get("vp")),
        description=str(payload.get("description") or "").strip() or None,
        image_url=str(payload.get("image_url") or "").strip() or None,
    )
    try:
        db.session.add(item)
        db.session.flush()
        log_audit("create", "item", item.id, f"Thêm Item {item.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_item(item)}), 201
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug vật phẩm đã tồn tại", 409)


@admin_api_bp.put("/items/<int:item_id>")
@admin_required
def update_item(item_id):
    item = db.session.get(Item, item_id)
    if item is None:
        return json_error("Không tìm thấy vật phẩm", 404)

    payload = request.get_json(silent=True) or {}
    try:
        if "name" in payload:
            name = str(payload["name"] or "").strip()
            if not name:
                return json_error("Tên vật phẩm không được trống", 400)
            item.name = name
        if "slug" in payload and str(payload["slug"]).strip():
            item.slug = slugify(payload["slug"])
        if "category" in payload:
            item.category = str(payload["category"] or "").strip() or None
        if "vp" in payload:
            item.vp = parse_opt_int(payload["vp"])
        if "description" in payload:
            item.description = str(payload["description"] or "").strip() or None
        if "image_url" in payload:
            item.image_url = str(payload["image_url"] or "").strip() or None

        log_audit("update", "item", item.id, f"Cập nhật Item {item.name}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_item(item)}), 200
    except IntegrityError:
        db.session.rollback()
        return json_error("Slug vật phẩm bị trùng", 409)


@admin_api_bp.delete("/items/<int:item_id>")
@admin_required
def delete_item(item_id):
    item = db.session.get(Item, item_id)
    if item is None:
        return json_error("Không tìm thấy vật phẩm", 404)
    name = item.name
    db.session.delete(item)
    log_audit("delete", "item", item_id, f"Xoá Item {name}")
    db.session.commit()
    return jsonify({"status": "success", "message": "Đã xoá vật phẩm"}), 200


# =========================================================================
# Featured Teams CRUD
# =========================================================================

@admin_api_bp.post("/featured-teams")
@admin_required
def create_featured_team():
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title") or "").strip()
    rental_code = str(payload.get("rental_code") or "").strip().upper()
    if not title or not rental_code:
        return json_error("Tiêu đề và mã rental là bắt buộc", 400)

    image_alts = payload.get("image_alts")
    if isinstance(image_alts, str):
        image_alts = [a.strip() for a in image_alts.split(",") if a.strip()]
    elif not isinstance(image_alts, list):
        image_alts = []

    team = FeaturedTeam(
        title=title,
        rental_code=rental_code,
        source=str(payload.get("source") or "PokeChamp").strip() or "PokeChamp",
        raw_text=str(payload.get("raw_text") or "").strip() or None,
        image_alts=image_alts,
        author_links=payload.get("author_links") if isinstance(payload.get("author_links"), list) else [],
    )
    try:
        db.session.add(team)
        db.session.flush()
        log_audit("create", "featured_team", team.id, f"Thêm Featured Team {team.rental_code}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_featured_team(team, include_raw_text=True)}), 201
    except IntegrityError:
        db.session.rollback()
        return json_error("Mã rental đã tồn tại", 409)


@admin_api_bp.put("/featured-teams/<int:team_id>")
@admin_required
def update_featured_team(team_id):
    team = db.session.get(FeaturedTeam, team_id)
    if team is None:
        return json_error("Không tìm thấy đội hình", 404)

    payload = request.get_json(silent=True) or {}
    try:
        if "title" in payload:
            title = str(payload["title"] or "").strip()
            if not title:
                return json_error("Tiêu đề không được trống", 400)
            team.title = title
        if "rental_code" in payload:
            code = str(payload["rental_code"] or "").strip().upper()
            if not code:
                return json_error("Mã rental không được trống", 400)
            team.rental_code = code
        if "source" in payload:
            team.source = str(payload["source"] or "PokeChamp").strip() or "PokeChamp"
        if "raw_text" in payload:
            team.raw_text = str(payload["raw_text"] or "").strip() or None
        if "image_alts" in payload:
            raw = payload["image_alts"]
            if isinstance(raw, str):
                team.image_alts = [a.strip() for a in raw.split(",") if a.strip()]
            elif isinstance(raw, list):
                team.image_alts = raw

        log_audit("update", "featured_team", team.id, f"Cập nhật Featured Team {team.rental_code}")
        db.session.commit()
        return jsonify({"status": "success", "data": serialize_featured_team(team, include_raw_text=True)}), 200
    except IntegrityError:
        db.session.rollback()
        return json_error("Mã rental bị trùng", 409)


@admin_api_bp.delete("/featured-teams/<int:team_id>")
@admin_required
def delete_featured_team(team_id):
    team = db.session.get(FeaturedTeam, team_id)
    if team is None:
        return json_error("Không tìm thấy đội hình", 404)
    code = team.rental_code
    db.session.delete(team)
    log_audit("delete", "featured_team", team_id, f"Xoá Featured Team {code}")
    db.session.commit()
    return jsonify({"status": "success", "message": "Đã xoá đội hình"}), 200
