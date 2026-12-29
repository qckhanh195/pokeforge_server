
from app.extensions import db
from app.models import Pokemon, Type, PokemonType, PokemonStat

from app.services.dataset.normalizers import (
    normalize_slug,
    normalize_types,
    normalize_integer,
    normalize_measurement,
    normalize_image_urls,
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

    # Cập nhật chiều cao: lưu theo mét.
    height = normalize_measurement(
        record.get("height"),
        measurement_type="height",
    )

    if height is not None:
        pokemon.height = height

    # Cập nhật cân nặng: lưu theo kg.
    weight = normalize_measurement(
        record.get("weight"),
        measurement_type="weight",
    )

    if weight is not None:
        pokemon.weight = weight

    # Cập nhật hình ảnh.
    image_urls = normalize_image_urls(
        record.get("image_urls")
    )

    # Hỗ trợ cả dataset chỉ có image_url.
    single_image_url = normalize_image_urls(
        record.get("image_url")
    )

    # Gộp danh sách ảnh, giữ thứ tự và loại bỏ URL trùng.
    merged_image_urls = list(dict.fromkeys(
        image_urls + single_image_url
    ))

    if merged_image_urls:
        pokemon.image_urls = merged_image_urls
        pokemon.image_url = merged_image_urls[0]

    # Cập nhật các chỉ số cơ bản.
    for source_field, stat_name in STAT_FIELDS.items():
        stat_value = normalize_integer(
            record.get(source_field)
        )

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

    # Đồng bộ Pokémon Types.
    types = normalize_types(record.get("types"))

    if types:
        PokemonType.query.filter_by(
            pokemon_id=pokemon.id
        ).delete(synchronize_session=False)

        for slot, type_name in enumerate(types, start=1):
            pokemon_type = get_or_create_type(type_name)

            db.session.add(
                PokemonType(
                    pokemon_id=pokemon.id,
                    type_id=pokemon_type.id,
                    slot=slot,
                )
            )

    return pokemon


def import_pokemon(records):
    success = 0

    for record in records:
        import_pokemon_record(record)
        success += 1

    db.session.flush()

    return success
