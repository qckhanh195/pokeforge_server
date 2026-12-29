"""
Bổ sung dữ liệu còn thiếu từ PokéAPI v2 vào PostgreSQL của pokeforge_server:
- natures (25 tính cách chuẩn)
- pokemon.height (mét), pokemon.weight (kg, nếu đang trống)
- pokemon.description, pokemon.genus, pokemon.generation
- pokemon_abilities (liên kết Ability + is_hidden + slot)
- pokemon_moves (liên kết Move học được, tạo Move mới nếu chưa có)

Cách chạy:
  cd d:\\mobile\\pokeforge_server
  python scripts/enrich_from_pokeapi.py
"""

import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models.game_data import Ability, Move, Nature, PokemonMove  # noqa: E402
from app.models.pokemon import Pokemon, PokemonAbility  # noqa: E402

POKEAPI_BASE = "https://pokeapi.co/api/v2"

NATURES = [
    ("Hardy", None, None),
    ("Lonely", "attack", "defense"),
    ("Brave", "attack", "speed"),
    ("Adamant", "attack", "special_attack"),
    ("Naughty", "attack", "special_defense"),
    ("Bold", "defense", "attack"),
    ("Docile", None, None),
    ("Relaxed", "defense", "speed"),
    ("Impish", "defense", "special_attack"),
    ("Lax", "defense", "special_defense"),
    ("Timid", "speed", "attack"),
    ("Hasty", "speed", "defense"),
    ("Serious", None, None),
    ("Jolly", "speed", "special_attack"),
    ("Naive", "speed", "special_defense"),
    ("Modest", "special_attack", "attack"),
    ("Mild", "special_attack", "defense"),
    ("Quiet", "special_attack", "speed"),
    ("Bashful", None, None),
    ("Rash", "special_attack", "special_defense"),
    ("Calm", "special_defense", "attack"),
    ("Gentle", "special_defense", "defense"),
    ("Sassy", "special_defense", "speed"),
    ("Careful", "special_defense", "special_attack"),
    ("Quirky", None, None),
]

ROMAN_GEN = {
    "i": 1,
    "ii": 2,
    "iii": 3,
    "iv": 4,
    "v": 5,
    "vi": 6,
    "vii": 7,
    "viii": 8,
    "ix": 9,
}


def title_case(slug: str) -> str:
    return " ".join(part.capitalize() for part in re.split(r"[-\s_]+", slug) if part)


def parse_generation(gen_name: str | None) -> int | None:
    if not gen_name:
        return None
    suffix = gen_name.lower().replace("generation-", "").strip()
    if suffix.isdigit():
        return int(suffix)
    return ROMAN_GEN.get(suffix)


def fetch_json(session: requests.Session, url: str) -> dict | None:
    try:
        res = session.get(url, timeout=15)
        if res.status_code != 200:
            return None
        return res.json()
    except requests.RequestException:
        return None


def seed_natures() -> int:
    added = 0
    for name, inc, dec in NATURES:
        exists = Nature.query.filter(db.func.lower(Nature.name) == name.lower()).first()
        if exists is None:
            db.session.add(
                Nature(name=name, increased_stat=inc, decreased_stat=dec)
            )
            added += 1
    db.session.commit()
    return added


def enrich_pokemon(session: requests.Session, limit: int | None = None):
    query = Pokemon.query.order_by(Pokemon.national_id.asc(), Pokemon.id.asc())
    if limit:
        query = query.limit(limit)
    all_pokemon = query.all()

    species_cache: dict[int, dict | None] = {}
    pokemon_cache: dict[int, dict | None] = {}

    ability_map = {a.slug: a for a in Ability.query.all()}
    move_map = {m.slug: m for m in Move.query.all()}

    updated_count = 0
    ab_links_added = 0
    mv_links_added = 0

    for idx, poke in enumerate(all_pokemon, start=1):
        nid = poke.national_id
        if nid not in pokemon_cache:
            pokemon_cache[nid] = fetch_json(session, f"{POKEAPI_BASE}/pokemon/{nid}")
        p_data = pokemon_cache[nid]
        if p_data is None:
            print(f"[{idx}/{len(all_pokemon)}] Skip {poke.slug} (#{nid}): not found")
            continue

        if nid not in species_cache:
            species_cache[nid] = fetch_json(
                session, f"{POKEAPI_BASE}/pokemon-species/{nid}"
            )
        s_data = species_cache[nid]

        # Height (m) & weight (kg)
        if poke.height is None and p_data.get("height") is not None:
            poke.height = round(float(p_data["height"]) / 10.0, 2)
        if poke.weight is None and p_data.get("weight") is not None:
            poke.weight = round(float(p_data["weight"]) / 10.0, 2)

        # Description, genus, generation from species
        if s_data:
            if not poke.generation:
                gen_name = (s_data.get("generation") or {}).get("name")
                poke.generation = parse_generation(gen_name)
            if not poke.genus:
                for g in s_data.get("genera") or []:
                    if (g.get("language") or {}).get("name") == "en":
                        poke.genus = str(g.get("genus") or "")[:100]
                        break
            if not poke.description:
                for entry in reversed(s_data.get("flavor_text_entries") or []):
                    if (entry.get("language") or {}).get("name") == "en":
                        text = re.sub(r"[\f\n\r]+", " ", str(entry.get("flavor_text") or "")).strip()
                        if text:
                            poke.description = text
                            break

        # Abilities
        existing_ab_ids = {
            row.ability_id
            for row in PokemonAbility.query.filter_by(pokemon_id=poke.id).all()
        }
        for ab_slot in p_data.get("abilities") or []:
            ab_slug = str((ab_slot.get("ability") or {}).get("name") or "").strip().lower()
            if not ab_slug:
                continue
            ab_obj = ability_map.get(ab_slug)
            if ab_obj is None:
                ab_obj = Ability(name=title_case(ab_slug), slug=ab_slug)
                db.session.add(ab_obj)
                db.session.flush()
                ability_map[ab_slug] = ab_obj
            if ab_obj.id not in existing_ab_ids:
                db.session.add(
                    PokemonAbility(
                        pokemon_id=poke.id,
                        ability_id=ab_obj.id,
                        is_hidden=bool(ab_slot.get("is_hidden")),
                        slot=int(ab_slot.get("slot") or 1),
                    )
                )
                existing_ab_ids.add(ab_obj.id)
                ab_links_added += 1

        # Moves (tối đa 40 chiêu đầu để giữ tốc độ & gọn DB)
        existing_mv_ids = {
            row.move_id
            for row in PokemonMove.query.filter_by(pokemon_id=poke.id).all()
        }
        for mv_entry in (p_data.get("moves") or [])[:40]:
            mv_slug = str((mv_entry.get("move") or {}).get("name") or "").strip().lower()
            if not mv_slug:
                continue
            mv_obj = move_map.get(mv_slug)
            if mv_obj is None:
                continue
            if mv_obj.id not in existing_mv_ids:
                db.session.add(
                    PokemonMove(
                        pokemon_id=poke.id,
                        move_id=mv_obj.id,
                        learn_method="pokeapi",
                        level_learned=0,
                        version_group="default",
                    )
                )
                existing_mv_ids.add(mv_obj.id)
                mv_links_added += 1

        updated_count += 1
        if idx % 20 == 0 or idx == len(all_pokemon):
            db.session.commit()
            print(
                f"[{idx}/{len(all_pokemon)}] updated={updated_count}, "
                f"abilities+={ab_links_added}, moves+={mv_links_added}"
            )
            time.sleep(0.1)


def main():
    app = create_app()
    with app.app_context():
        print("1) Seeding 25 natures...")
        added_natures = seed_natures()
        print(f"   Added {added_natures} natures.")

        print("2) Enriching pokemon (height, weight, description, genus, generation, abilities, moves)...")
        with requests.Session() as session:
            enrich_pokemon(session)

        print("Done!")


if __name__ == "__main__":
    main()
