import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app import create_app
from app.extensions import db
from app.models.user import User
from firebase_admin import auth

app = create_app()

with app.app_context():
    email = input("Email cần kiểm tra: ").strip().lower()

    firebase_app = app.extensions["firebase_app"]
    firebase_user = auth.get_user_by_email(
        email,
        app=firebase_app
    )

    print("\n=== FIREBASE ===")
    print("Email:", firebase_user.email)
    print("UID:", firebase_user.uid)
    print("Email Verified:", firebase_user.email_verified)

    print("\n=== POSTGRESQL ===")

    users = User.query.filter(
        db.func.lower(User.email) == email
    ).all()

    for user in users:
        print("\nID:", user.id)
        print("Email:", user.email)
        print("UID:", user.firebase_uid)
        print("Role:", user.role)
        print("Active:", user.is_active)
        print("UID trùng:", user.firebase_uid == firebase_user.uid)

    print("\n=== KIỂM TRA UID ===")

    uid_users = User.query.filter(
        User.firebase_uid == firebase_user.uid
    ).all()

    for user in uid_users:
        print(
            f"UID thuộc user ID={user.id}, "
            f"email={user.email}, role={user.role}"
        )