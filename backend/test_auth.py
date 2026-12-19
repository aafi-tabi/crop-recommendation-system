from db.database import get_db
from services.auth_service import register_user
from services.admin_service import (
    create_crop, edit_crop, remove_crop,
    set_user_role, remove_user,
)

db = next(get_db())

crop = create_crop(db, "Test Crop", "Temporary")
print(crop.id, crop.name)

for action in [
    lambda: create_crop(db, "Test Crop"),
    lambda: create_crop(db, "   "),
    lambda: remove_crop(db, 999),
    lambda: set_user_role(db, 1, "manager"),
    lambda: remove_user(db, 1),
]:
    try:
        action()
    except ValueError as error:
        print(error)

edit_crop(db, crop.id, "Test Crop 2", "Changed")
remove_crop(db, crop.id)
print("crop deleted")

user = register_user(db, "Temp User", "temp@mail.com", "pass123")
print(set_user_role(db, user.id, "expert").role)
remove_user(db, user.id)
print("user deleted")

db.close()