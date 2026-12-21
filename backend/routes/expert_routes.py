from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db.database import get_db
from routes.dependencies import require_roles
from routes.recommendation_routes import to_response
from services.expert_service import get_all_recommendations, get_recommendation_for_review
from services.advice_service import add_advice

router = APIRouter()


class AdviceRequest(BaseModel):
    text: Any = None


@router.get("/recommendations")
def list_recommendations(user=Depends(require_roles("expert")), db=Depends(get_db)):
    return get_all_recommendations(db)


@router.get("/recommendations/{recommendation_id}")
def recommendation_details(recommendation_id: int, user=Depends(require_roles("expert")), db=Depends(get_db)):
    try:
        entry = get_recommendation_for_review(db, recommendation_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    return to_response(entry)


@router.post("/recommendations/{recommendation_id}/advice")
def create_advice(recommendation_id: int, data: AdviceRequest, user=Depends(require_roles("expert")), db=Depends(get_db)):
    try:
        advice = add_advice(db, user["user_id"], recommendation_id, data.text)
    except ValueError as error:
        status = 404 if str(error) == "Recommendation not found" else 400
        raise HTTPException(status_code=status, detail=str(error))
    return {
        "id": advice.id,
        "recommendation_id": advice.recommendation_id,
        "text": advice.text,
        "created_at": advice.created_at,
    }