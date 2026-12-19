import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.database import engine
from app.models import Base
from app.routes import api_router

logger = logging.getLogger("orders")


def wait_for_database() -> None:
    last_error: Exception | None = None
    for attempt in range(30):
        try:
            Base.metadata.create_all(engine)
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception as error:
            last_error = error
            logger.warning("База ещё не готова, попытка %s", attempt + 1)
            time.sleep(1)
    raise RuntimeError("Не удалось подключиться к PostgreSQL") from last_error


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logging.basicConfig(level=logging.INFO)
    wait_for_database()
    yield


app = FastAPI(
    title="Заказы",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    redirect_slashes=False,
    lifespan=lifespan,
)
app.include_router(api_router)


def field_errors(exc: RequestValidationError) -> dict[str, str]:
    fields: dict[str, str] = {}
    for error in exc.errors():
        location = [part for part in error.get("loc", ()) if part != "body"]
        key = str(location[-1]) if location else "form"
        message = error.get("msg", "Проверьте значение")
        if message.startswith("Value error, "):
            message = message.removeprefix("Value error, ")
        fields.setdefault(key, message)
    return fields


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": "Проверьте поля", "fields": field_errors(exc)},
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok"}
