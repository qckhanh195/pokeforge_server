import firebase_admin

from pathlib import Path
from firebase_admin import credentials


def init_firebase(app):
    """
    Initialize Firebase Admin SDK.
    """

    credentials_path = app.config.get("FIREBASE_CREDENTIALS")

    if not credentials_path:
        app.extensions["firebase_app"] = None
        app.logger.warning("Firebase credentials not configured.")
        return

    credentials_path = Path(credentials_path)

    if not credentials_path.is_absolute():
        credentials_path = Path(app.root_path).parent / credentials_path

    if not credentials_path.exists():
        app.extensions["firebase_app"] = None
        app.logger.warning(
            "Firebase credentials file not found: %s",
            credentials_path
        )
        return

    try:
        firebase_app = firebase_admin.get_app("pokeforge")

    except ValueError:
        credential = credentials.Certificate(str(credentials_path))

        firebase_app = firebase_admin.initialize_app(
            credential,
            name="pokeforge"
        )

    app.extensions["firebase_app"] = firebase_app
    app.logger.info("Firebase Admin SDK initialized.")