# =============================================================================
#  Filename: app/api/v1/api.py
#
#  Short Description: Main v1 API router aggregation.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Aggregates all version 1 API endpoints under /v1."""

from fastapi import APIRouter

from app.api.v1.endpoints import chat, health, trips

api_router = APIRouter(prefix="/v1")
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(trips.router)
