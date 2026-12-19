from sqlalchemy.exc import SQLAlchemyError
from db.soil_recommendation_queries import get_recommendation
from db.advice_queries import save_advice

MAX_LENGTH = 2000


def add_advice(db, expert_id, recommendation_id, text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Advice cannot be empty")

    text = text.strip()
    if len(text) > MAX_LENGTH:
        raise ValueError(f"Advice cannot be longer than {MAX_LENGTH} characters")

    if get_recommendation(db, recommendation_id) is None:
        raise ValueError("Recommendation not found")

    try:
        return save_advice(db, recommendation_id, expert_id, text)
    except SQLAlchemyError:
        db.rollback()
        raise ValueError("Could not save the advice")