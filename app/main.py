# =============================================================================
#  Filename: app/main.py
#
#  Short Description: FastAPI entrypoint mounting version 1 API and NiceGUI frontend.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Main application entrypoint configuring FastAPI, CORS, API routers, and NiceGUI."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from nicegui import app as nicegui_app, ui
from app.api.v1.api import api_router
from app.core.config import get_settings
from app.core.logger import logger
from app.core.telemetry import setup_telemetry
from app.memory.sqlite_memory import AsyncVectorMemory
from app.ui.pages import init_ui

_settings = get_settings()
_memory_store = AsyncVectorMemory(_settings.database_path)
setup_telemetry(port=6006)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manages application startup and shutdown events."""
    logger.info("Initializing TravelGenie services...")
    await _memory_store.initialize()
    logger.info("Database and memory engine ready.")
    yield
    logger.info("TravelGenie services shutting down.")


app = FastAPI(
    title=_settings.app_name,
    version=_settings.version,
    debug=_settings.debug,
    lifespan=lifespan,
)

# CORS Middleware lockdown
app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID"],
)

# Include Version 1 REST API endpoints
app.include_router(api_router)

# Mount NiceGUI interactive frontend
init_ui(_memory_store)
ui.run_with(app, mount_path="/")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=_settings.host,
        port=_settings.port,
        reload=_settings.debug,
    )
