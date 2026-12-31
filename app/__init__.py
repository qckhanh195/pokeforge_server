
from flask import Flask, jsonify, send_from_directory
from app.auth.firebase import init_firebase
from app.config import Config
from app.extensions import db, migrate, cors
from app.routes import register_routes
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(config_class=Config):
    flask_app = Flask(
    __name__,
    instance_relative_config=True,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

    flask_app.config.from_object(config_class)

    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    cors_origins = flask_app.config.get("CORS_ORIGINS", ["*"])
    allow_credentials = "*" not in cors_origins
    if "*" not in cors_origins:
        import re
        cors_origins = list(cors_origins) + [
            re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"),
        ]
    cors.init_app(
        flask_app,
        resources={r"/api/*": {"origins": cors_origins}},
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        supports_credentials=allow_credentials,
        max_age=600,
    )

    # Initialize Firebase
    init_firebase(flask_app)

    import app.models

    register_routes(flask_app)

    @flask_app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "message": "Resource not found"
        }), 404

    @flask_app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Internal server error"
        }), 500


    @flask_app.get("/")
    def index():
        return jsonify({
            "status": "success",
            "message": "PokeForge API is running",
            "version": "1.0.0"
        })

    @flask_app.get("/privacy-policy")
    def privacy_policy():
        return send_from_directory(str(BASE_DIR / "docs"), "privacy-policy.html")

    return flask_app