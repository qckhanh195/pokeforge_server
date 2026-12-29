
from app.extensions import db


class Ability(db.Model):
    __tablename__ = "abilities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)
    pokemon_count = db.Column(db.Integer)

    def __repr__(self):
        return f"<Ability {self.name}>"


class Move(db.Model):
    __tablename__ = "moves"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    slug = db.Column(db.String(120), unique=True, nullable=False)

    type_id = db.Column(
        db.Integer,
        db.ForeignKey("types.id"),
        nullable=True
    )

    category = db.Column(db.String(30))
    target = db.Column(db.String(50))
    power = db.Column(db.Integer)
    accuracy = db.Column(db.Integer)
    pp = db.Column(db.Integer)
    priority = db.Column(db.Integer, default=0)
    description = db.Column(db.Text)

    type = db.relationship("Type")

    def __repr__(self):
        return f"<Move {self.name}>"


class Item(db.Model):
    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    slug = db.Column(db.String(120), unique=True, nullable=False)

    category = db.Column(db.String(100))
    vp = db.Column(db.Integer)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))

    def __repr__(self):
        return f"<Item {self.name}>"


class Nature(db.Model):
    __tablename__ = "natures"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    increased_stat = db.Column(db.String(30))
    decreased_stat = db.Column(db.String(30))

    def __repr__(self):
        return f"<Nature {self.name}>"


class PokemonMove(db.Model):
    __tablename__ = "pokemon_moves"

    id = db.Column(db.Integer, primary_key=True)

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    move_id = db.Column(
        db.Integer,
        db.ForeignKey("moves.id", ondelete="CASCADE"),
        nullable=False
    )

    learn_method = db.Column(db.String(50))
    level_learned = db.Column(db.Integer)
    version_group = db.Column(db.String(100))

    pokemon = db.relationship("Pokemon", back_populates="moves")
    move = db.relationship("Move")

    __table_args__ = (
        db.UniqueConstraint(
            "pokemon_id",
            "move_id",
            "learn_method",
            "version_group",
            name="uq_pokemon_move_method_version"
        ),
    )
