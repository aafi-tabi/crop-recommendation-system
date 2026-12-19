from sqlalchemy.exc import SQLAlchemyError
from db.crop_queries import find_crop_by_name
from db.soil_recommendation_queries import save_recommendation, get_recommendation
from services.validation_service import validate_soil_values
from services.model_service import get_top3


def create_recommendation(db, user_id, values):
    cleaned = validate_soil_values(values)
    top_crops = get_top3(cleaned)

    crop_pairs = []
    for name, score in top_crops:
        crop = find_crop_by_name(db, name)
        if crop is None:
            raise ValueError(f"Crop '{name}' is not in the database")
        crop_pairs.append((crop.id, score))

    try:
        recommendation = save_recommendation(
            db,
            user_id,
            cleaned["n"],
            cleaned["p"],
            cleaned["k"],
            cleaned["ph"],
            cleaned["temperature"],
            cleaned["humidity"],
            cleaned["rainfall"],
            crop_pairs,
        )
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not save the recommendation")

    return get_recommendation(db, recommendation.id)