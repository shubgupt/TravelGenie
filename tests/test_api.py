# =============================================================================
#  Filename: tests/test_api.py
#
#  Short Description: Integration tests for FastAPI endpoints: health, chat, and trips.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""API endpoint integration test suite."""

import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health_endpoint() -> None:
    """Verifies that /v1/health returns status healthy and system metrics."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/v1/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "cpu_percent" in data
    assert "memory_percent" in data


@pytest.mark.asyncio
async def test_trips_create_and_get() -> None:
    """Verifies trip creation and retrieval via /v1/trips."""
    trip_payload = {
        "trip_id": "napa_weekend_2026",
        "user_id": "shubhagam_traveler",
        "destination": "Napa Valley",
        "dates": "Oct 16-18, 2026",
        "estimated_total_usd": 2100.0,
        "confirmed_activities": ["Schramsberg Cave Tasting", "Westwood Hills Trail Hike"],
        "notes": "Anniversary trip"
    }

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        post_res = await ac.post("/v1/trips/", json=trip_payload)
        assert post_res.status_code == 201

        get_res = await ac.get("/v1/trips/napa_weekend_2026")
        assert get_res.status_code == 200
        saved = get_res.json()
        assert saved["destination"] == "Napa Valley"
        assert saved["estimated_total_usd"] == 2100.0
