
import os
from pathlib import Path
from dotenv import load_dotenv

# Xác định thư mục gốc dự án
BASE_DIR = Path(__file__).resolve().parent.parent

# Đọc biến môi trường từ .env
load_dotenv(BASE_DIR / ".env")


class Config:
    # Flask
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "dev-secret-key-change-this"
    )

    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    # Database
    INSTANCE_DIR = BASE_DIR / "instance"
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    DATABASE_PATH = os.getenv(
        "DATABASE_PATH",
        str(INSTANCE_DIR / "pokeforge.db")
    )

    SQLALCHEMY_DATABASE_URI = f"sqlite:///{Path(DATABASE_PATH).as_posix()}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB
    UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"

    # Firebase
    FIREBASE_CREDENTIALS = os.getenv(
        "FIREBASE_CREDENTIALS",
        ""
    )
    FIREBASE_CREDENTIALS_JSON = os.getenv(
        "FIREBASE_CREDENTIALS_JSON",
        ""
    )

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8
