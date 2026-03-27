"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.core.config import settings
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize application resources at startup."""
    setup_logging(settings.log_level)
    yield


def create_app() -> FastAPI:
    """Build and configure FastAPI application instance."""
    app = FastAPI(
        title="MIM Sale Bot",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(health_router, prefix="/api/v1")
    return app


app = create_app()
