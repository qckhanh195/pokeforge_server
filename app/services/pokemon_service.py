from app.repositories.pokemon_repository import PokemonRepository


def serialize_pokemon(pokemon):
    pokemon_types = PokemonRepository.get_types(pokemon.id)
    pokemon_stats = PokemonRepository.get_stats(pokemon.id)
    pokemon_abilities = sorted(
        list(pokemon.abilities or []),
        key=lambda a: (a.slot or 1),
    )

    image_urls = pokemon.image_urls if isinstance(pokemon.image_urls, list) else []
    if not image_urls and pokemon.image_url:
        image_urls = [pokemon.image_url]

    return {
        "id": pokemon.id,
        "national_id": pokemon.national_id,
        "name": pokemon.name,
        "slug": pokemon.slug,
        "description": pokemon.description,
        "genus": pokemon.genus,
        "generation": pokemon.generation,
        "height": pokemon.height,
        "weight": pokemon.weight,
        "image_url": pokemon.image_url or (image_urls[0] if image_urls else None),
        "image_urls": image_urls,
        "sprite_url": pokemon.sprite_url,
        "is_legendary": pokemon.is_legendary,
        "is_mythical": pokemon.is_mythical,

        "types": [
            {
                "id": item.type.id,
                "name": item.type.name,
                "slug": item.type.slug,
                "color": item.type.color,
            }
            for item in pokemon_types
        ],

        "abilities": [
            {
                "id": item.ability.id,
                "name": item.ability.name,
                "slug": item.ability.slug,
                "is_hidden": bool(item.is_hidden),
            }
            for item in pokemon_abilities
            if item.ability is not None
        ],

        "stats": {
            item.stat_name: item.base_value
            for item in pokemon_stats
        },

        "total": sum(
            item.base_value for item in pokemon_stats
        ),
    }


def get_pokemon_list(
    page=1,
    per_page=20,
    search=None,
    type_name=None,
    legendary=None,
    mythical=None,
    sort="national_id",
    order="asc",
):
    pagination = PokemonRepository.get_all(
        page=page,
        per_page=per_page,
        search=search,
        type_name=type_name,
        legendary=legendary,
        mythical=mythical,
        sort=sort,
        order=order,
    )

    return {
        "items": [
            serialize_pokemon(pokemon)
            for pokemon in pagination.items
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


def get_pokemon_detail(pokemon_id):
    pokemon = PokemonRepository.get_by_id(pokemon_id)

    if pokemon is None:
        return None

    return serialize_pokemon(pokemon)