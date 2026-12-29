
from flask import (
    Blueprint,
    jsonify,
    g,
    current_app,
    request,
    session,
)

from firebase_admin import auth as firebase_auth

from app.auth.service import (
    sync_user_from_firebase,
    serialize_user,
)

from app.auth.decorators import auth_required


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/sync")
def sync_account():
    firebase_app = current_app.extensions.get("firebase_app")

    if firebase_app is None:
        return jsonify({
            "status": "error",
            "message": "Authentication service unavailable",
        }), 503

    authorization = request.headers.get("Authorization", "")

    if not authorization.startswith("Bearer "):
        return jsonify({
            "status": "error",
            "message": "Missing authentication token",
        }), 401

    token = authorization.split(" ", 1)[1].strip()

    if not token:
        return jsonify({
            "status": "error",
            "message": "Invalid authentication token",
        }), 401

    try:
        decoded_token = firebase_auth.verify_id_token(
            token,
            app=firebase_app,
        )

        user = sync_user_from_firebase(decoded_token)

        # Create Flask session for Web Admin
        session.clear()
        session["user_id"] = user.id
        session.permanent = True

        return jsonify({
            "status": "success",
            "message": "Account synchronized successfully",
            "data": {
                "user": serialize_user(user),
            },
        }), 200

    except ValueError as error:
        session.clear()

        return jsonify({
            "status": "error",
            "message": str(error),
        }), 409

    except Exception:
        current_app.logger.exception(
            "Firebase account synchronization failed"
        )

        session.clear()

        return jsonify({
            "status": "error",
            "message": "Unable to synchronize account",
        }), 401


@auth_bp.get("/me")
@auth_required
def get_current_user():
    return jsonify({
        "status": "success",
        "data": {
            "user": serialize_user(g.current_user),
        },
    }), 200


@auth_bp.patch("/me")
@auth_required
def update_current_user():
    payload = request.get_json(silent=True) or {}
    user = g.current_user

    if "display_name" in payload:
        name = str(payload.get("display_name") or "").strip()
        if name:
            user.display_name = name[:100]

    if "avatar_url" in payload:
        avatar = payload.get("avatar_url")
        user.avatar_url = str(avatar).strip()[:500] if avatar else None

    from app.extensions import db
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Profile updated successfully",
        "data": {
            "user": serialize_user(user),
        },
    }), 200


@auth_bp.post("/logout")
def logout_account():
    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logged out successfully",
    }), 200
