from sqlalchemy import select
from db.models import Crop, RecommendationCrop


def add_crop(db, name, description=""):
    crop = Crop(name=name, description=description)
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return crop


def update_crop(db, crop_id, name, description):
    crop = db.get(Crop, crop_id)
    if crop is None:
        return None
    crop.name = name
    crop.description = description
    db.commit()
    return crop


def delete_crop(db, crop_id):
    crop = db.get(Crop, crop_id)
    if crop is None:
        return False
    db.delete(crop)
    db.commit()
    return True


def list_crops(db):
    return db.scalars(select(Crop).order_by(Crop.name)).all()


def is_crop_in_use(db, crop_id):
    row = db.scalars(
        select(RecommendationCrop).where(RecommendationCrop.crop_id == crop_id)
    ).first()
    return row is not None


def find_crop_by_name(db, name):
    return db.scalars(select(Crop).where(Crop.name == name)).first()