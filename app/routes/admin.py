from flask import Blueprint, render_template
from app.auth.decorators import admin_page_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/login")
def login_page():
    return render_template("auth/login.html")


@admin_bp.get("/")
@admin_page_required
def admin_home():
    return render_template("admin/dashboard.html")