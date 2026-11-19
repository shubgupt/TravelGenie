# =============================================================================
#  Filename: app/api/v1/endpoints/trips.py
#
#  Short Description: Trip state and itinerary management endpoint.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Trip persistence and itinerary state endpoints."""

from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from app.core.logger import logger

router = APIRouter(prefix="/trips", tags=["Trips"])

# In-memory trip store for active sessions (persisted to DB in Milestone 2)
_ACTIVE_TRIPS: Dict[str, "TripDetailsResponse"] = {}


class TripDetailsResponse(BaseModel):
    """Strict schema describing saved trip details."""

    model_config = ConfigDict(strict=True, extra="forbid")

    trip_id: str
    user_id: str
    destination: str
    dates: str
    estimated_total_usd: float
    confirmed_activities: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


@router.get("/{trip_id}", response_model=TripDetailsResponse)
async def get_trip(trip_id: str) -> TripDetailsResponse:
    """Retrieves an active trip draft by UUID identifier."""
    if trip_id not in _ACTIVE_TRIPS:
        logger.warning(f"Trip ID '{trip_id}' not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trip '{trip_id}' does not exist.",
        )
    return _ACTIVE_TRIPS[trip_id]


@router.post("/", response_model=TripDetailsResponse, status_code=status.HTTP_201_CREATED)
async def create_or_save_trip(trip: TripDetailsResponse) -> TripDetailsResponse:
    """Saves or updates a trip draft."""
    _ACTIVE_TRIPS[trip.trip_id] = trip
    logger.info(f"Saved trip '{trip.trip_id}' for user '{trip.user_id}'")
    return trip
