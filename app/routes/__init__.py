from app.routes.health import health_bp
from app.routes.pokemon import pokemon_bp


def register_routes(flask_app):
    flask_app.register_blueprint(
        health_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        pokemon_bp,
        url_prefix="/api/v1",
    )