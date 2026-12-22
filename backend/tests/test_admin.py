import pytest
from services.admin_service import create_crop, edit_crop, remove_crop, set_user_role, remove_user
from services.auth_service import register_user


def test_add_edit_and_delete_crop(db):
    crop = create_crop(db, "Test Crop", "Temporary")
    assert edit_crop(db, crop.id, "New Name").name == "New Name"
    remove_crop(db, crop.id)
    with pytest.raises(ValueError, match="not found"):
        remove_crop(db, crop.id)


def test_crop_name_rules(db):
    create_crop(db, "Test Crop")
    with pytest.raises(ValueError, match="already used"):
        create_crop(db, "Test Crop")
    with pytest.raises(ValueError, match="required"):
        create_crop(db, "   ")


def test_change_role_and_delete_user(db):
    user = register_user(db, "Temp User", "temp@mail.com", "pass123")
    assert user.role == "farmer"
    assert set_user_role(db, user.id, "expert").role == "expert"
    with pytest.raises(ValueError, match="farmer, expert or admin"):
        set_user_role(db, user.id, "manager")
    remove_user(db, user.id)
    with pytest.raises(ValueError, match="not found"):
        remove_user(db, user.id)
