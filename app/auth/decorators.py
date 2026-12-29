
from functools import wraps

from flask import (
    request,
    jsonify,
    g,
    current_app,
    session,
    redirect,
    url_for,
)

from firebase_admin import auth as firebase_auth

from app.extensions import db
from app.models.user import User


def auth_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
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
        except Exception:
            return jsonify({
                "status": "error",
                "message": "Invalid or expired authentication token",
            }), 401

        user = User.query.filter_by(
            firebase_uid=decoded_token["uid"]
        ).first()

        if user is None:
            return jsonify({
                "status": "error",
                "message": "User not synchronized. Call /auth/sync first.",
            }), 403

        if not user.is_active:
            return jsonify({
                "status": "error",
                "message": "Your account has been disabled",
            }), 403

        g.current_user = user
        g.firebase_token = decoded_token

        return func(*args, **kwargs)

    return wrapper


def admin_required(func):
    @wraps(func)
    @auth_required
    def wrapper(*args, **kwargs):
        if g.current_user.role != "admin":
            return jsonify({
                "status": "error",
                "message": "Administrator permission required",
            }), 403

        return func(*args, **kwargs)

    return wrapper


def admin_page_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("admin.login_page"))

        user = db.session.get(User, user_id)

        if user is None or not user.is_active:
            session.clear()
            return redirect(url_for("admin.login_page"))

        if user.role != "admin":
            session.clear()
            return redirect(url_for("admin.login_page"))

        g.current_user = user

        return view_func(*args, **kwargs)

    return wrapper
