from sqlalchemy import select
from db.models import SoilData, Recommendation, RecommendationCrop, Crop


def save_recommendation(db, user_id, n, p, k, ph, temperature, humidity, rainfall, top_crops):
    soil = SoilData(
        user_id=user_id,
        n=n,
        p=p,
        k=k,
        ph=ph,
        temperature=temperature,
        humidity=humidity,
        rainfall=rainfall,
    )
    db.add(soil)
    db.flush()

    recommendation = Recommendation(soil_id=soil.id)
    db.add(recommendation)
    db.flush()

    for crop_id, score in top_crops:
        db.add(RecommendationCrop(
            recommendation_id=recommendation.id,
            crop_id=crop_id,
            score=score,
        ))

    db.commit()
    db.refresh(recommendation)
    return recommendation


def list_recommendations_by_farmer(db, user_id):
    query = (
        select(Recommendation, SoilData)
        .join(SoilData, Recommendation.soil_id == SoilData.id)
        .where(SoilData.user_id == user_id)
        .order_by(Recommendation.created_at.desc())
    )
    return db.execute(query).all()


def get_recommendation(db, recommendation_id):
    row = db.execute(
        select(Recommendation, SoilData)
        .join(SoilData, Recommendation.soil_id == SoilData.id)
        .where(Recommendation.id == recommendation_id)
    ).first()
    if row is None:
        return None

    recommendation, soil = row
    crops = db.execute(
        select(Crop.name, RecommendationCrop.score)
        .join(Crop, Crop.id == RecommendationCrop.crop_id)
        .where(RecommendationCrop.recommendation_id == recommendation_id)
        .order_by(RecommendationCrop.score.desc())
    ).all()

    return {"recommendation": recommendation, "soil": soil, "crops": crops}


def list_all_recommendations(db):
    query = (
        select(Recommendation, SoilData)
        .join(SoilData, Recommendation.soil_id == SoilData.id)
        .order_by(Recommendation.created_at.desc())
    )
    return db.execute(query).all()