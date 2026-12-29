
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User


def sync_user_from_firebase(decoded_token):
    firebase_uid = decoded_token.get("uid")
    email = decoded_token.get("email")
    display_name = decoded_token.get("name")
    avatar_url = decoded_token.get("picture")
    email_verified = decoded_token.get("email_verified", False)

    if not firebase_uid:
        raise ValueError("Firebase UID is missing")

    if email:
        email = email.strip().lower()

    # 1. Tìm tài khoản theo Firebase UID hiện tại
    user = User.query.filter_by(
        firebase_uid=firebase_uid
    ).first()

    # 2. Nếu UID chưa tồn tại, tìm tài khoản PostgreSQL theo email
    if user is None and email:
        existing_email = User.query.filter(
            db.func.lower(User.email) == email
        ).first()

        if existing_email:
            # Chỉ liên kết lại khi Firebase xác nhận email
            if not email_verified:
                raise ValueError(
                    "Email must be verified before account linking"
                )

            # Kiểm tra UID mới chưa thuộc tài khoản khác
            uid_owner = User.query.filter_by(
                firebase_uid=firebase_uid
            ).first()

            if uid_owner and uid_owner.id != existing_email.id:
                raise ValueError(
                    "Firebase UID is already associated with another account"
                )

            # Giữ nguyên bản ghi và dữ liệu liên quan
            user = existing_email
            user.firebase_uid = firebase_uid

        else:
            # Không tìm thấy tài khoản cũ: tạo tài khoản mới
            user = User(
                firebase_uid=firebase_uid,
                email=email,
                display_name=display_name,
                avatar_url=avatar_url,
                role="user",
                is_active=True
            )

            db.session.add(user)

    elif user is None:
        raise ValueError("Firebase email is missing")

    # 3. Cập nhật thông tin cơ bản
    # Không thay đổi role và is_active của tài khoản cũ
    user.email = email or user.email
    user.display_name = display_name
    user.avatar_url = avatar_url

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        raise ValueError(
            "Unable to synchronize user account"
        )

    return user


def serialize_user(user):
    return {
        "id": user.id,
        "firebase_uid": user.firebase_uid,
        "email": user.email,
        "display_name": user.display_name,
        "avatar_url": user.avatar_url,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": (
            user.created_at.isoformat()
            if user.created_at else None
        )
    }
