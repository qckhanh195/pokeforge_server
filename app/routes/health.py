
from flask import Blueprint, jsonify
from sqlalchemy import text

from app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    return jsonify({
        "status": "success",
        "message": "PokeForge Backend is running",
        "service": "pokeforge_server"
    }), 200


@health_bp.get("/health/database")
def database_check():
    try:
        db.session.execute(text("SELECT 1"))

        return jsonify({
            "status": "success",
            "message": "Database connection successful",
            "database": "PostgreSQL"
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500
