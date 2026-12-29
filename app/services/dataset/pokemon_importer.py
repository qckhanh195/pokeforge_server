from app.extensions import db
from app.models import Pokemon, Type, PokemonType, PokemonStat

from app.services.dataset.normalizers import (
    normalize_slug,
    normalize_types,
    normalize_integer,
    normalize_float,
)


STAT_FIELDS = {
    "hp": "hp",
    "attack": "attack",
    "defense": "defense",
    "special_attack": "special-attack",
    "special_defense": "special-defense",
    "speed": "speed",
}


def get_or_create_type(type_name):
    slug = normalize_slug(type_name)

    pokemon_type = Type.query.filter_by(slug=slug).first()

    if pokemon_type is None:
        pokemon_type = Type(
            name=type_name,
            slug=slug,
        )

        db.session.add(pokemon_type)
        db.session.flush()

    return pokemon_type


def import_pokemon_record(record):
    name = str(record["name"]).strip()
    slug = normalize_slug(name)

    pokemon = Pokemon.query.filter_by(slug=slug).first()

    if pokemon is None:
        pokemon = Pokemon(
            name=name,
            slug=slug,
            national_id=normalize_integer(record["national_id"]),
        )

        db.session.add(pokemon)
        db.session.flush()

    else:
        pokemon.name = name
        pokemon.national_id = normalize_integer(
            record["national_id"]
        )

    # Import các chỉ số cơ bản
    for source_field, stat_name in STAT_FIELDS.items():
        stat_value = normalize_integer(record.get(source_field))

        if stat_value is None:
            continue

        stat = PokemonStat.query.filter_by(
            pokemon_id=pokemon.id,
            stat_name=stat_name,
        ).first()

        if stat is None:
            stat = PokemonStat(
                pokemon_id=pokemon.id,
                stat_name=stat_name,
                base_value=stat_value,
            )
            db.session.add(stat)
        else:
            stat.base_value = stat_value

    # Đồng bộ Pokémon Types
    PokemonType.query.filter_by(
        pokemon_id=pokemon.id
    ).delete(synchronize_session=False)

    for slot, type_name in enumerate(
        normalize_types(record.get("types")),
        start=1,
    ):
        pokemon_type = get_or_create_type(type_name)

        db.session.add(
            PokemonType(
                pokemon_id=pokemon.id,
                type_id=pokemon_type.id,
                slot=slot,
            )
        )

    # Đồng bộ weight nếu dataset cung cấp
    weight = normalize_float(record.get("weight"))

    if weight is not None:
        pokemon.weight = weight

    return pokemon


def import_pokemon(records):
    success = 0

    for record in records:
        import_pokemon_record(record)
        success += 1

    db.session.flush()

    return success