from db.user_queries import find_user_by_id
from services.token_service import decode_token


def check_role(db, token, allowed_roles):
    data = decode_token(token)
    user = find_user_by_id(db, data["user_id"])
    if user is None:
        raise ValueError("User no longer exists")
    if user.role not in allowed_roles:
        raise PermissionError("Access denied")
    return {"user_id": user.id, "role": user.role}