from sqlalchemy import select
from db.models import Advice


def save_advice(db, recommendation_id, expert_id, text):
    advice = Advice(
        recommendation_id=recommendation_id,
        expert_id=expert_id,
        text=text,
    )
    db.add(advice)
    db.commit()
    db.refresh(advice)
    return advice


def list_advice_by_recommendation(db, recommendation_id):
    return db.scalars(
        select(Advice)
        .where(Advice.recommendation_id == recommendation_id)
        .order_by(Advice.created_at)
    ).all()