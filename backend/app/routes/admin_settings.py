from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.crud import admin_settings as crud
from app.schemas import AdminSettingIn, AdminSettingOut

router = APIRouter(prefix="/api/admin-settings", tags=["admin-settings"])


@router.get("", response_model=list[AdminSettingOut])
def list_admin_settings(db: Session = Depends(get_db)) -> list[AdminSettingOut]:
    return crud.list_all(db)


@router.get("/{item_id}", response_model=AdminSettingOut)
def get_admin_setting(item_id: int, db: Session = Depends(get_db)) -> AdminSettingOut:
    item = crud.get_by_id(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    return item


@router.post("", response_model=AdminSettingOut, status_code=201)
def create_admin_setting(payload: AdminSettingIn, db: Session = Depends(get_db)) -> AdminSettingOut:
    return crud.create(db, payload)


@router.put("/{item_id}", response_model=AdminSettingOut)
def update_admin_setting(
    item_id: int, payload: AdminSettingIn, db: Session = Depends(get_db)
) -> AdminSettingOut:
    item = crud.get_by_id(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    return crud.update(db, item, payload)


@router.delete("/{item_id}", status_code=204)
def delete_admin_setting(item_id: int, db: Session = Depends(get_db)) -> None:
    item = crud.get_by_id(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    crud.delete(db, item)
