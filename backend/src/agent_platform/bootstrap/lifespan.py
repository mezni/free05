from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from agent_platform.config import get_settings
from agent_platform.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def application_lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    settings = get_settings()

    configure_logging(settings)

    logger.info(
        "application_starting",
        app_name=settings.app_name,
        environment=settings.app_env,
        version=settings.app_version,
    )

    app.state.settings = settings

    try:
        yield
    finally:
        logger.info("application_stopping")
