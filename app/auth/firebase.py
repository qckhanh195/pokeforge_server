import json
from pathlib import Path

import firebase_admin
from firebase_admin import credentials


def init_firebase(app):
    """Initialize Firebase Admin SDK from JSON env var or credentials file."""

    raw_json = (app.config.get("FIREBASE_CREDENTIALS_JSON") or "").strip()
    credentials_path = (app.config.get("FIREBASE_CREDENTIALS") or "").strip()

    # Fallback: if raw JSON was placed directly in FIREBASE_CREDENTIALS
    if not raw_json and credentials_path.startswith("{"):
        raw_json = credentials_path
        credentials_path = ""

    if not raw_json and not credentials_path:
        app.extensions["firebase_app"] = None
        app.logger.warning(
            "Firebase credentials not configured. Set FIREBASE_CREDENTIALS or FIREBASE_CREDENTIALS_JSON."
        )
        return

    try:
        try:
            firebase_app = firebase_admin.get_app("pokeforge")
        except ValueError:
            if raw_json:
                service_account_info = json.loads(raw_json)
                credential = credentials.Certificate(service_account_info)
            else:
                path = Path(credentials_path)
                if not path.is_absolute():
                    project_root = Path(app.root_path).parent
                    path = project_root / path

                if not path.is_file():
                    app.extensions["firebase_app"] = None
                    app.logger.error("Firebase credentials file not found: %s", path)
                    return

                credential = credentials.Certificate(str(path))

            firebase_app = firebase_admin.initialize_app(
                credential,
                name="pokeforge"
            )

        app.extensions["firebase_app"] = firebase_app
        app.logger.info("Firebase Admin SDK initialized successfully.")

    except Exception:
        app.extensions["firebase_app"] = None
        app.logger.exception("Failed to initialize Firebase Admin SDK.")
