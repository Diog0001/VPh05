from sqlalchemy.orm import Session

from app.models import BehaviorMetric


def list_all(db: Session) -> list[BehaviorMetric]:
    return db.query(BehaviorMetric).order_by(BehaviorMetric.created_at.desc()).limit(200).all()


def get_by_application_id(db: Session, application_id: int) -> BehaviorMetric | None:
    return db.get(BehaviorMetric, application_id)
