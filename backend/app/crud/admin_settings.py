from sqlalchemy.orm import Session

from app.models import AdminSetting
from app.schemas import AdminSettingIn


def list_all(db: Session) -> list[AdminSetting]:
    return db.query(AdminSetting).order_by(AdminSetting.id.asc()).all()


def get_by_id(db: Session, item_id: int) -> AdminSetting | None:
    return db.get(AdminSetting, item_id)


def create(db: Session, payload: AdminSettingIn) -> AdminSetting:
    item = AdminSetting(services=payload.services, budget_range=payload.budget_range)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update(db: Session, item: AdminSetting, payload: AdminSettingIn) -> AdminSetting:
    item.services = payload.services
    item.budget_range = payload.budget_range
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: AdminSetting) -> None:
    db.delete(item)
    db.commit()
