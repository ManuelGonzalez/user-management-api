import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from starlette.requests import Request
from starlette.responses import Response

from app.api.routes.health import router as health_router
from app.api.routes.users import router as users_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.base import Base
from app.db.session import engine
from app.models import user  # noqa: F401

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize local database tables when explicitly enabled."""

    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
    logger.info("application_started", extra={"environment": settings.environment})
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="RESTful API for user management with validation, persistence and tests.",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> Response:
    """Log validation errors before delegating to FastAPI's default 422 response."""

    logger.info(
        "request_validation_failed",
        extra={"path": request.url.path, "errors": exc.errors()},
    )
    return await request_validation_exception_handler(request, exc)


app.include_router(health_router)
app.include_router(users_router)
