from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db.database import get_db
from routes.dependencies import require_roles
from services.recommendation_service import create_recommendation
from services.history_service import get_history, get_history_entry

router = APIRouter()


class SoilRequest(BaseModel):
    n: Any = None
    p: Any = None
    k: Any = None
    ph: Any = None
    temperature: Any = None
    humidity: Any = None
    rainfall: Any = None


def to_response(entry):
    recommendation = entry["recommendation"]
    soil = entry["soil"]
    return {
        "id": recommendation.id,
        "created_at": recommendation.created_at,
        "soil": {
            "n": soil.n,
            "p": soil.p,
            "k": soil.k,
            "ph": soil.ph,
            "temperature": soil.temperature,
            "humidity": soil.humidity,
            "rainfall": soil.rainfall,
        },
        "crops": [{"crop": name, "score": score} for name, score in entry["crops"]],
        "advice": [
            {"id": a.id, "expert_id": a.expert_id, "text": a.text, "created_at": a.created_at}
            for a in entry.get("advice", [])
        ],
    }


@router.post("/recommend")
def recommend(data: SoilRequest, user=Depends(require_roles("farmer")), db=Depends(get_db)):
    try:
        result = create_recommendation(db, user["user_id"], data.model_dump())
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    return to_response(result)


@router.get("/history")
def history(user=Depends(require_roles("farmer")), db=Depends(get_db)):
    return get_history(db, user["user_id"])


@router.get("/history/{recommendation_id}")
def history_entry(recommendation_id: int, user=Depends(require_roles("farmer")), db=Depends(get_db)):
    try:
        entry = get_history_entry(db, user["user_id"], recommendation_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    return to_response(entry)