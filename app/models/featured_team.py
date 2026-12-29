
from datetime import datetime, timezone

from app.extensions import db


class FeaturedTeam(db.Model):
    __tablename__ = "featured_teams"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False, index=True)
    rental_code = db.Column(
        db.String(30),
        unique=True,
        nullable=False,
        index=True
    )

    # Danh sách tác giả và liên kết nguồn
    author_links = db.Column(db.JSON)

    # Alt text của ảnh Pokémon, Type và Item
    image_alts = db.Column(db.JSON)

    # Nội dung text thu thập từ trang nguồn
    raw_text = db.Column(db.Text)

    source = db.Column(
        db.String(100),
        default="PokeChamp",
        nullable=False
    )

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

    def __repr__(self):
        return f"<FeaturedTeam {self.rental_code}: {self.title}>"
