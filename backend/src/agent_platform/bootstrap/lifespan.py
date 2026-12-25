from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from agent_platform.config import get_settings
from agent_platform.core.logging import configure_logging, get_logger
from agent_platform.infrastructure.persistence.database import Database

logger = get_logger(__name__)


@asynccontextmanager
async def application_lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    settings = get_settings()

    configure_logging(settings)

    database = Database(settings)

    app.state.settings = settings
    app.state.database = database

    logger.info(
        "application_starting",
        app_name=settings.app_name,
        environment=settings.app_env,
        version=settings.app_version,
    )

    try:
        yield
    finally:
        await database.dispose()
        logger.info("application_stopping")
