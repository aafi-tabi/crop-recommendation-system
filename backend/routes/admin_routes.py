from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db.database import get_db
from routes.dependencies import require_roles
from services.admin_service import (
    get_all_users, set_user_role, remove_user,
    get_all_crops, create_crop, edit_crop, remove_crop,
)

router = APIRouter()


class RoleRequest(BaseModel):
    role: Any = None


class CropRequest(BaseModel):
    name: Any = None
    description: Any = ""


def user_to_dict(user):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


def crop_to_dict(crop):
    return {"id": crop.id, "name": crop.name, "description": crop.description}


def to_http_error(error):
    message = str(error)
    if message.endswith("not found"):
        return HTTPException(status_code=404, detail=message)
    if "cannot be deleted" in message:
        return HTTPException(status_code=409, detail=message)
    return HTTPException(status_code=400, detail=message)


@router.get("/users")
def list_users(user=Depends(require_roles("admin")), db=Depends(get_db)):
    return [user_to_dict(u) for u in get_all_users(db)]


@router.put("/users/{user_id}/role")
def change_user_role(user_id: int, data: RoleRequest, user=Depends(require_roles("admin")), db=Depends(get_db)):
    try:
        updated = set_user_role(db, user_id, data.role)
    except ValueError as error:
        raise to_http_error(error)
    return user_to_dict(updated)


@router.delete("/users/{user_id}")
def delete_user(user_id: int, user=Depends(require_roles("admin")), db=Depends(get_db)):
    try:
        remove_user(db, user_id)
    except ValueError as error:
        raise to_http_error(error)
    return {"message": "User deleted"}


@router.get("/crops")
def list_crops(user=Depends(require_roles("admin")), db=Depends(get_db)):
    return [crop_to_dict(c) for c in get_all_crops(db)]


@router.post("/crops")
def add_crop(data: CropRequest, user=Depends(require_roles("admin")), db=Depends(get_db)):
    try:
        crop = create_crop(db, data.name, data.description)
    except ValueError as error:
        raise to_http_error(error)
    return crop_to_dict(crop)


@router.put("/crops/{crop_id}")
def update_crop(crop_id: int, data: CropRequest, user=Depends(require_roles("admin")), db=Depends(get_db)):
    try:
        crop = edit_crop(db, crop_id, data.name, data.description)
    except ValueError as error:
        raise to_http_error(error)
    return crop_to_dict(crop)


@router.delete("/crops/{crop_id}")
def delete_crop(crop_id: int, user=Depends(require_roles("admin")), db=Depends(get_db)):
    try:
        remove_crop(db, crop_id)
    except ValueError as error:
        raise to_http_error(error)
    return {"message": "Crop deleted"}