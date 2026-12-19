from sqlalchemy.orm import Session, joinedload

from app.models import Application, BehaviorMetric
from app.schemas import ApplicationIn


def list_all(db: Session) -> list[Application]:
    return (
        db.query(Application)
        .options(joinedload(Application.metrics))
        .order_by(Application.created_at.desc())
        .limit(200)
        .all()
    )


def get_by_id(db: Session, item_id: int) -> Application | None:
    return (
        db.query(Application)
        .options(joinedload(Application.metrics))
        .filter(Application.id == item_id)
        .one_or_none()
    )


def create(db: Session, payload: ApplicationIn, client_ip: str | None) -> Application:
    application = Application(
        first_name=payload.first_name,
        last_name=payload.last_name,
        middle_name=payload.middle_name,
        phone=payload.phone,
        email=payload.email,
        company=payload.company,
        business_info=payload.business_info,
        niche=payload.niche,
        company_size=payload.company_size,
        business_size=payload.business_size,
        role=payload.role,
        task_type=payload.task_type,
        task_volume=payload.task_volume,
        need_volume=payload.need_volume,
        deadline=payload.deadline,
        service_id=payload.service_id,
        product_interest=payload.product_interest,
        budget=payload.budget,
        contact_method=payload.contact_method,
        convenient_time=payload.convenient_time,
        comment=payload.comment,
        client_ip=client_ip,
    )
    db.add(application)
    db.flush()
    db.add(
        BehaviorMetric(
            application_id=application.id,
            time_on_page_sec=payload.metrics.time_on_page_sec,
            visit_count=payload.metrics.visit_count,
            clicks=payload.metrics.clicks,
            hover_targets=payload.metrics.hover_targets,
            extra=payload.metrics.extra,
        )
    )
    db.commit()
    db.refresh(application)
    return get_by_id(db, application.id) or application
