from fastapi import APIRouter

from app.routes.admin_settings import router as admin_settings_router
from app.routes.applications import router as applications_router
from app.routes.behavior_metrics import router as behavior_metrics_router

api_router = APIRouter()
api_router.include_router(admin_settings_router)
api_router.include_router(applications_router)
api_router.include_router(behavior_metrics_router)
