from fastapi import FastAPI

from agent_platform.api.exception_handlers import register_exception_handlers
from agent_platform.api.middleware.correlation_id import CorrelationIdMiddleware
from agent_platform.bootstrap.lifespan import application_lifespan
from agent_platform.config import get_settings
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()

app = FastAPI(
    title="Agent Platform API",
    version=settings.app_version,
    description="Enterprise Agent Platform Control Plane",
    lifespan=application_lifespan,
)

app.add_middleware(
    CorrelationIdMiddleware,
    header_name=settings.correlation_id_header,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID"],
)

register_exception_handlers(app)


@app.get("/health/live", tags=["health"])
async def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": settings.app_name,
    }


@app.get("/health/ready", tags=["health"])
async def readiness() -> dict[str, str]:
    from fastapi import HTTPException

    from agent_platform.health import database_is_ready

    if not database_is_ready(settings):
        raise HTTPException(
            status_code=503,
            detail="Database is not ready",
        )

    return {
        "status": "ready",
        "service": settings.app_name,
    }
