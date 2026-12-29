from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User


def sync_user_from_firebase(decoded_token):

    firebase_uid = decoded_token.get("uid")
    email = decoded_token.get("email")
    display_name = decoded_token.get("name")
    avatar_url = decoded_token.get("picture")

    if not firebase_uid:
        raise ValueError("Firebase UID is missing")

    user = User.query.filter_by(
        firebase_uid=firebase_uid
    ).first()

    if user is None:

        # Không tự động liên kết hai Firebase UID khác nhau
        # chỉ vì chúng có cùng email.
        if email:
            existing_email = User.query.filter_by(
                email=email
            ).first()

            if existing_email:
                raise ValueError(
                    "Email is already associated with another account"
                )

        user = User(
            firebase_uid=firebase_uid,
            email=email,
            display_name=display_name,
            avatar_url=avatar_url,
            role="user",
            is_active=True
        )

        db.session.add(user)

    else:
        user.email = email
        user.display_name = display_name
        user.avatar_url = avatar_url

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        raise ValueError("Unable to synchronize user account")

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