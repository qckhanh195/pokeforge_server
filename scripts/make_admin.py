import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()

with app.app_context():
    email = input("Email cần cấp quyền Admin: ").strip().lower()

    user = User.query.filter(
        db.func.lower(User.email) == email
    ).first()

    if user is None:
        print("Không tìm thấy tài khoản!")
        sys.exit(1)

    print("\nThông tin tài khoản:")
    print("Email:", user.email)
    print("Firebase UID:", user.firebase_uid)
    print("Role hiện tại:", user.role)

    confirm = input("\nXác nhận cấp quyền Admin? (y/n): ")

    if confirm.lower() == "y":
        user.role = "admin"
        db.session.commit()
        print("\nĐã cấp quyền Admin thành công!")
    else:
        print("Đã hủy.")