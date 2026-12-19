from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.crud import behavior_metrics as crud
from app.schemas import BehaviorMetricOut

router = APIRouter(prefix="/api/behavior-metrics", tags=["behavior-metrics"])


@router.get("", response_model=list[BehaviorMetricOut])
def list_behavior_metrics(db: Session = Depends(get_db)) -> list[BehaviorMetricOut]:
    return crud.list_all(db)


@router.get("/{application_id}", response_model=BehaviorMetricOut)
def get_behavior_metric(application_id: int, db: Session = Depends(get_db)) -> BehaviorMetricOut:
    item = crud.get_by_application_id(db, application_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Метрики не найдены")
    return item
