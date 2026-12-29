
from datetime import datetime, timezone

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    firebase_uid = db.Column(
        db.String(128),
        unique=True,
        nullable=False,
        index=True
    )

    email = db.Column(db.String(255), unique=True, index=True)
    display_name = db.Column(db.String(100))
    avatar_url = db.Column(db.String(500))

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    is_active = db.Column(db.Boolean, default=True)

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

    favorites = db.relationship(
        "Favorite",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    teams = db.relationship(
        "Team",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.email}>"


class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    pokemon_id = db.Column(
        db.Integer,
        db.ForeignKey("pokemon.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    user = db.relationship(
        "User",
        back_populates="favorites"
    )

    pokemon = db.relationship("Pokemon")

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "pokemon_id",
            name="uq_user_favorite_pokemon"
        ),
    )
