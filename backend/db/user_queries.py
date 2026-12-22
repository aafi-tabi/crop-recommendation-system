from sqlalchemy import select
from db.models import User, SoilData, Advice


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


def is_user_in_use(db, user_id):
    soil = db.scalars(select(SoilData).where(SoilData.user_id == user_id)).first()
    advice = db.scalars(select(Advice).where(Advice.expert_id == user_id)).first()
    return soil is not None or advice is not None

def find_user_by_id(db, user_id):
    return db.get(User, user_id)