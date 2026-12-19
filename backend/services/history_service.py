from db.soil_recommendation_queries import list_recommendations_by_farmer, get_recommendation
from db.advice_queries import list_advice_by_recommendation


def get_history(db, user_id):
    rows = list_recommendations_by_farmer(db, user_id)
    history = []
    for recommendation, soil in rows:
        history.append({
            "id": recommendation.id,
            "created_at": recommendation.created_at,
            "n": soil.n,
            "p": soil.p,
            "k": soil.k,
            "ph": soil.ph,
            "temperature": soil.temperature,
            "humidity": soil.humidity,
            "rainfall": soil.rainfall,
        })
    return history


def get_history_entry(db, user_id, recommendation_id):
    result = get_recommendation(db, recommendation_id)
    if result is None or result["soil"].user_id != user_id:
        raise ValueError("Recommendation not found")

    advice = list_advice_by_recommendation(db, recommendation_id)
    return {
        "recommendation": result["recommendation"],
        "soil": result["soil"],
        "crops": result["crops"],
        "advice": advice,
    }