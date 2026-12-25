from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.config import get_settings
from agent_platform.health import database_is_ready

settings = get_settings()

app = FastAPI(
    title="Agent Platform API",
    version="0.1.0",
    description="Enterprise Agent Platform Control Plane",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID"],
)


@app.get("/health/live", tags=["health"])
def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": settings.app_name,
    }


@app.get("/health/ready", tags=["health"])
def readiness() -> dict[str, str]:
    if not database_is_ready(settings):
        raise HTTPException(
            status_code=503,
            detail="Database is not ready",
        )

    return {
        "status": "ready",
        "service": settings.app_name,
    }
