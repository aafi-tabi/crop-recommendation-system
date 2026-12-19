from sqlalchemy import select
from models import User


def create_user(db, name, email, password_hash, role):
    user = User(name=name, email=email, password_hash=password_hash, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def find_user_by_email(db, email):
    return db.scalars(select(User).where(User.email == email)).first()


def list_users(db):
    return db.scalars(select(User)).all()


def change_role(db, user_id, new_role):
    user = db.get(User, user_id)
    if user is None:
        return None
    user.role = new_role
    db.commit()
    return user


def delete_user(db, user_id):
    user = db.get(User, user_id)
    if user is None:
        return False
    db.delete(user)
    db.commit()
    return True