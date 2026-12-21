from db.soil_recommendation_queries import list_all_recommendations, get_recommendation
from db.advice_queries import list_advice_by_recommendation


def get_all_recommendations(db):
    rows = list_all_recommendations(db)
    items = []
    for recommendation, soil in rows:
        items.append({
            "id": recommendation.id,
            "created_at": recommendation.created_at,
            "farmer_id": soil.user_id,
            "n": soil.n,
            "p": soil.p,
            "k": soil.k,
            "ph": soil.ph,
            "temperature": soil.temperature,
            "humidity": soil.humidity,
            "rainfall": soil.rainfall,
        })
    return items


def get_recommendation_for_review(db, recommendation_id):
    result = get_recommendation(db, recommendation_id)
    if result is None:
        raise ValueError("Recommendation not found")
    advice = list_advice_by_recommendation(db, recommendation_id)
    return {
        "recommendation": result["recommendation"],
        "soil": result["soil"],
        "crops": result["crops"],
        "advice": advice,
    }