
from datetime import datetime, timezone

from app.extensions import db


class Team(db.Model):
    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    format = db.Column(db.String(50))
    is_public = db.Column(db.Boolean, default=False)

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

    user = db.relationship(
        "User",
        back_populates="teams"
    )

    members = db.relationship(
        "TeamPokemon",
        back_populates="team",
        cascade="all, delete-orphan",
        order_by="TeamPokemon.slot"
    )


class TeamPokemon(db.Model):
    __tablename__ = "team_pokemon"

    id = db.Column(db.Integer, primary_key=True)

    team_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False
    )

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id"),
        nullable=False
    )

    item_id = db.Column(
        db.Integer,
        db.ForeignKey("items.id")
    )

    nature_id = db.Column(
        db.Integer,
        db.ForeignKey("natures.id")
    )

    ability_id = db.Column(
        db.Integer,
        db.ForeignKey("abilities.id")
    )

    nickname = db.Column(db.String(100))
    level = db.Column(db.Integer, default=50)

    gender = db.Column(db.String(20))
    tera_type_id = db.Column(
        db.Integer,
        db.ForeignKey("types.id")
    )

    slot = db.Column(db.Integer, nullable=False)

    team = db.relationship(
        "Team",
        back_populates="members"
    )

    pokemon = db.relationship("Pokemon")
    item = db.relationship("Item")
    nature = db.relationship("Nature")
    ability = db.relationship("Ability")
    tera_type = db.relationship("Type")

    moves = db.relationship(
        "TeamPokemonMove",
        back_populates="team_pokemon",
        cascade="all, delete-orphan"
    )

    evs = db.relationship(
        "TeamPokemonEV",
        back_populates="team_pokemon",
        cascade="all, delete-orphan"
    )

    ivs = db.relationship(
        "TeamPokemonIV",
        back_populates="team_pokemon",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_id",
            "slot",
            name="uq_team_slot"
        ),
    )


class TeamPokemonMove(db.Model):
    __tablename__ = "team_pokemon_moves"

    id = db.Column(db.Integer, primary_key=True)

    team_pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("team_pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    move_id = db.Column(
        db.Integer,
        db.ForeignKey("moves.id"),
        nullable=False
    )

    slot = db.Column(db.Integer, nullable=False)

    team_pokemon = db.relationship(
        "TeamPokemon",
        back_populates="moves"
    )

    move = db.relationship("Move")

    __table_args__ = (
        db.UniqueConstraint(
            "team_pokemon_id",
            "slot",
            name="uq_team_pokemon_move_slot"
        ),
    )


class TeamPokemonEV(db.Model):
    __tablename__ = "team_pokemon_evs"

    id = db.Column(db.Integer, primary_key=True)

    team_pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("team_pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    stat_name = db.Column(db.String(30), nullable=False)
    value = db.Column(db.Integer, default=0, nullable=False)

    team_pokemon = db.relationship(
        "TeamPokemon",
        back_populates="evs"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_pokemon_id",
            "stat_name",
            name="uq_team_pokemon_ev"
        ),
    )


class TeamPokemonIV(db.Model):
    __tablename__ = "team_pokemon_ivs"

    id = db.Column(db.Integer, primary_key=True)

    team_pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("team_pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    stat_name = db.Column(db.String(30), nullable=False)
    value = db.Column(db.Integer, default=31, nullable=False)

    team_pokemon = db.relationship(
        "TeamPokemon",
        back_populates="ivs"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_pokemon_id",
            "stat_name",
            name="uq_team_pokemon_iv"
        ),
    )
