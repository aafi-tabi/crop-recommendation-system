import bcrypt
from sqlalchemy.exc import IntegrityError
from db.user_queries import create_user, find_user_by_email
from services.token_service import create_token


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, password_hash):
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def register_user(db, name, email, password):
    if not name or not email or not password:
        raise ValueError("All fields are required")
    if find_user_by_email(db, email) is not None:
        raise ValueError("Email already in use")
    try:
        return create_user(db, name, email, hash_password(password), "farmer")
    except IntegrityError:
        db.rollback()
        raise ValueError("Email already in use")


def login_user(db, email, password):
    if not email or not password:
        raise ValueError("Email and password are required")
    user = find_user_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        raise ValueError("Wrong email or password")
    return user

def login_and_get_token(db, email, password):
    user = login_user(db, email, password)
    return create_token(user)