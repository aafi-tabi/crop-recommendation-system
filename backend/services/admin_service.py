from sqlalchemy.exc import SQLAlchemyError
from db.user_queries import list_users, change_role, delete_user, is_user_in_use
from db.crop_queries import add_crop, update_crop, delete_crop, list_crops, is_crop_in_use, find_crop_by_name

VALID_ROLES = ["farmer", "expert", "admin"]


def get_all_users(db):
    return list_users(db)


def set_user_role(db, user_id, new_role):
    if new_role not in VALID_ROLES:
        raise ValueError("Role must be farmer, expert or admin")
    user = change_role(db, user_id, new_role)
    if user is None:
        raise ValueError("User not found")
    return user


def remove_user(db, user_id):
    if is_user_in_use(db, user_id):
        raise ValueError("This user has saved data and cannot be deleted")
    try:
        deleted = delete_user(db, user_id)
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not delete the user")
    if not deleted:
        raise ValueError("User not found")


def get_all_crops(db):
    return list_crops(db)


def create_crop(db, name, description=""):
    name = (name or "").strip()
    if not name:
        raise ValueError("Crop name is required")
    if find_crop_by_name(db, name) is not None:
        raise ValueError("Crop name already used")
    try:
        return add_crop(db, name, description or "")
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not save the crop")


def edit_crop(db, crop_id, name, description=""):
    name = (name or "").strip()
    if not name:
        raise ValueError("Crop name is required")
    existing = find_crop_by_name(db, name)
    if existing is not None and existing.id != crop_id:
        raise ValueError("Crop name already used")
    try:
        crop = update_crop(db, crop_id, name, description or "")
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not save the crop")
    if crop is None:
        raise ValueError("Crop not found")
    return crop


def remove_crop(db, crop_id):
    if is_crop_in_use(db, crop_id):
        raise ValueError("This crop is used in saved recommendations and cannot be deleted")
    try:
        deleted = delete_crop(db, crop_id)
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not delete the crop")
    if not deleted:
        raise ValueError("Crop not found")