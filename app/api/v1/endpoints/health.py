# =============================================================================
#  Filename: app/api/v1/endpoints/health.py
#
#  Short Description: System health check and resource monitoring endpoint.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Health and system metrics endpoint."""

import psutil
from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict

from app.core.config import get_settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Strict schema for health status response."""

    model_config = ConfigDict(strict=True, extra="forbid")

    status: str
    version: str
    cpu_percent: float
    memory_percent: float


@router.get("/health", response_model=HealthResponse)
async def get_health() -> HealthResponse:
    """Returns application health status and current host resource utilization."""
    settings = get_settings()
    cpu_usage = float(psutil.cpu_percent(interval=None))
    mem_info = psutil.virtual_memory()

    return HealthResponse(
        status="healthy",
        version=settings.version,
        cpu_percent=cpu_usage,
        memory_percent=float(mem_info.percent),
    )
