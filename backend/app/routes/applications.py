import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.crud import admin_settings as admin_crud
from app.crud import applications as crud
from app.schemas import ApplicationIn, ApplicationOut

logger = logging.getLogger("orders")
router = APIRouter(prefix="/api/applications", tags=["applications"])


def client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        hop = forwarded.split(",")[0].strip()
        return hop[:64] or None
    if request.client and request.client.host:
        return request.client.host[:64]
    return None


@router.get("", response_model=list[ApplicationOut])
def list_applications(db: Session = Depends(get_db)) -> list[ApplicationOut]:
    return crud.list_all(db)


@router.get("/{item_id}", response_model=ApplicationOut)
def get_application(item_id: int, db: Session = Depends(get_db)) -> ApplicationOut:
    item = crud.get_by_id(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return item


@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(
    payload: ApplicationIn, request: Request, db: Session = Depends(get_db)
) -> ApplicationOut | JSONResponse:
    try:
        payload.require_contact()
    except ValueError as error:
        message = str(error)
        return JSONResponse(
            status_code=422,
            content={"detail": "Проверьте поля", "fields": {"phone": message, "email": message}},
        )

    if payload.service_id is not None:
        service = admin_crud.get_by_id(db, payload.service_id)
        if service is None:
            return JSONResponse(
                status_code=422,
                content={"detail": "Проверьте поля", "fields": {"service_id": "Выберите услугу из списка"}},
            )
        if not payload.product_interest:
            payload.product_interest = service.services

    try:
        return crud.create(db, payload, client_ip(request))
    except Exception:
        db.rollback()
        logger.exception("Не удалось записать заявку")
        return JSONResponse(status_code=500, content={"detail": "Не удалось сохранить заявку"})
