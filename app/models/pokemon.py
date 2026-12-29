
from datetime import datetime, timezone

from app.extensions import db



class Pokemon(db.Model):
    __tablename__ = "pokemon"

    id = db.Column(db.Integer, primary_key=True)

    # ID gốc từ nguồn dữ liệu
    national_id = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    name = db.Column(db.String(100), nullable=False, index=True)
    slug = db.Column(db.String(120), unique=True, nullable=False)

    description = db.Column(db.Text)
    genus = db.Column(db.String(100))

    # Chiều cao (mét) và cân nặng (kg)
    height = db.Column(db.Float)
    weight = db.Column(db.Float)

    generation = db.Column(db.Integer, index=True)

    # Hình ảnh
    sprite_url = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    image_urls = db.Column(db.JSON, default=list)

    is_legendary = db.Column(db.Boolean, default=False)
    is_mythical = db.Column(db.Boolean, default=False)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    types = db.relationship(
        "PokemonType",
        back_populates="pokemon",
        cascade="all, delete-orphan"
    )

    stats = db.relationship(
        "PokemonStat",
        back_populates="pokemon",
        cascade="all, delete-orphan"
    )

    abilities = db.relationship(
        "PokemonAbility",
        back_populates="pokemon",
        cascade="all, delete-orphan"
    )

    moves = db.relationship(
        "PokemonMove",
        back_populates="pokemon",
        cascade="all, delete-orphan"
    )

    outgoing_evolutions = db.relationship(
        "Evolution",
        foreign_keys="Evolution.from_pokemon_id",
        back_populates="from_pokemon",
        cascade="all, delete-orphan"
    )

    incoming_evolutions = db.relationship(
        "Evolution",
        foreign_keys="Evolution.to_pokemon_id",
        back_populates="to_pokemon"
    )

    def __repr__(self):
        return f"<Pokemon {self.national_id}: {self.name}>"


class Type(db.Model):
    __tablename__ = "types"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )

    slug = db.Column(db.String(120), unique=True, nullable=False)
    color = db.Column(db.String(20))

    def __repr__(self):
        return f"<Type {self.name}>"


class PokemonType(db.Model):
    __tablename__ = "pokemon_types"

    id = db.Column(db.Integer, primary_key=True)

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    type_id = db.Column(
        db.Integer,
        db.ForeignKey("types.id", ondelete="CASCADE"),
        nullable=False
    )

    slot = db.Column(db.Integer, default=1, nullable=False)

    pokemon = db.relationship(
        "Pokemon",
        back_populates="types"
    )

    type = db.relationship("Type")

    __table_args__ = (
        db.UniqueConstraint(
            "pokemon_id",
            "type_id",
            name="uq_pokemon_type"
        ),
    )


class PokemonStat(db.Model):
    __tablename__ = "pokemon_stats"

    id = db.Column(db.Integer, primary_key=True)

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    stat_name = db.Column(db.String(30), nullable=False)
    base_value = db.Column(db.Integer, nullable=False)

    pokemon = db.relationship(
        "Pokemon",
        back_populates="stats"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "pokemon_id",
            "stat_name",
            name="uq_pokemon_stat"
        ),
    )


class PokemonAbility(db.Model):
    __tablename__ = "pokemon_abilities"

    id = db.Column(db.Integer, primary_key=True)

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    ability_id = db.Column(
        db.Integer,
        db.ForeignKey("abilities.id", ondelete="CASCADE"),
        nullable=False
    )

    is_hidden = db.Column(db.Boolean, default=False)
    slot = db.Column(db.Integer, default=1)

    pokemon = db.relationship(
        "Pokemon",
        back_populates="abilities"
    )

    ability = db.relationship("Ability")

    __table_args__ = (
        db.UniqueConstraint(
            "pokemon_id",
            "ability_id",
            name="uq_pokemon_ability"
        ),
    )


class Evolution(db.Model):
    __tablename__ = "evolutions"

    id = db.Column(db.Integer, primary_key=True)

    from_pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    to_pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    condition = db.Column(db.String(255))
    min_level = db.Column(db.Integer)
    item_name = db.Column(db.String(100))
    trigger = db.Column(db.String(100))

    from_pokemon = db.relationship(
        "Pokemon",
        foreign_keys=[from_pokemon_id],
        back_populates="outgoing_evolutions"
    )

    to_pokemon = db.relationship(
        "Pokemon",
        foreign_keys=[to_pokemon_id],
        back_populates="incoming_evolutions"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "from_pokemon_id",
            "to_pokemon_id",
            name="uq_evolution_pair"
        ),
    )
