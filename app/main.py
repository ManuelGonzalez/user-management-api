import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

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

app.include_router(health_router)
app.include_router(users_router)
