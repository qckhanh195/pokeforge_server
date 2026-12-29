import os
from pathlib import Path
from dotenv import load_dotenv

# Xác định thư mục gốc dự án
BASE_DIR = Path(__file__).resolve().parent.parent

# Đọc biến môi trường từ .env
load_dotenv(BASE_DIR / ".env")


def _build_postgres_uri() -> str:
    raw_url = (os.getenv("DATABASE_URL") or "").strip()

    if not raw_url:
        raise RuntimeError(
            "DATABASE_URL is required and must point to a PostgreSQL database."
        )

    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql+psycopg://", 1)

    if raw_url.startswith("postgresql://"):
        return raw_url.replace("postgresql://", "postgresql+psycopg://", 1)

    if raw_url.startswith("postgresql+psycopg://"):
        return raw_url

    raise RuntimeError(
        "DATABASE_URL must be a PostgreSQL connection string (postgresql://...)."
    )


class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is required.")

    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    # Database (PostgreSQL only)
    INSTANCE_DIR = BASE_DIR / "instance"
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    SQLALCHEMY_DATABASE_URI = _build_postgres_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }

    # Upload
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"

    # Firebase
    FIREBASE_CREDENTIALS = os.getenv("FIREBASE_CREDENTIALS", "")
    FIREBASE_CREDENTIALS_JSON = os.getenv(
        "FIREBASE_CREDENTIALS_JSON", ""
    )

    # CORS
    _DEFAULT_CORS_ORIGINS = ",".join([
        "https://qckhanh.id.vn",
        "https://qckhanh195.github.io",
        "http://127.0.0.1:5000",
        "http://localhost:5000",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ])

    CORS_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "CORS_ORIGINS",
            _DEFAULT_CORS_ORIGINS
        ).split(",")
        if origin.strip()
    ]

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8