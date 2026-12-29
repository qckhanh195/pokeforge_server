from app.routes.health import health_bp
from app.routes.pokemon import pokemon_bp
from app.routes.game_data import game_data_bp
from app.routes.featured_teams import featured_teams_bp
from app.routes.auth import auth_bp
from app.routes.favorites import favorites_bp
from app.routes.teams import teams_bp
from app.routes.admin import admin_bp
from app.routes.admin_api import admin_api_bp


def register_routes(flask_app):
    flask_app.register_blueprint(
        health_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        pokemon_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        game_data_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        featured_teams_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        auth_bp,
        url_prefix="/api/v1/auth"
    )

    flask_app.register_blueprint(
        favorites_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        teams_bp,
        url_prefix="/api/v1",
    )

    flask_app.register_blueprint(
        admin_bp,
        url_prefix="/admin"
    )

    flask_app.register_blueprint(
        admin_api_bp,
        url_prefix="/api/v1/admin"
    )