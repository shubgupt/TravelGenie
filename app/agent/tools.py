# =============================================================================
#  Filename: app/agent/tools.py
#
#  Short Description: Free and mock travel tools for weather, lodging, dining, and costs.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Tool suite for travel planning with deterministic caching."""

import json
from typing import Any, Dict, List
import urllib.request
from app.cache.tool_cache import cached_tool
from app.core.logger import logger


@cached_tool(ttl_seconds=3600)
def check_seasonality(destination: str) -> Dict[str, Any]:
    """Provides historical seasonality, weather highlights, and prime travel windows.

    Args:
        destination: Region or city name (e.g. 'Napa Valley').

    Returns:
        Structured dictionary of seasonal recommendations.
    """
    logger.debug(f"Checking seasonality for: {destination}")
    dest_lower = destination.lower()

    if "napa" in dest_lower:
        return {
            "destination": "Napa Valley",
            "prime_windows": [
                {"period": "March - May (Spring)", "vibe": "Mustard blossoms, mild 65°F, fewer crowds"},
                {"period": "September - October (Harvest)", "vibe": "Grape crush, vibrant energy, warm 80°F"}
            ],
            "recommendation": "For a romantic weekend, late April or early October offers peak charm."
        }

    return {
        "destination": destination,
        "prime_windows": [{"period": "May - September", "vibe": "Pleasant weather"}],
        "recommendation": "Shoulder season (May or September) generally balances weather and cost."
    }


@cached_tool(ttl_seconds=1800)
def get_live_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetches real-time weather from Open-Meteo free API without API keys.

    Args:
        latitude: Geographic latitude coordinate.
        longitude: Geographic longitude coordinate.

    Returns:
        Dictionary with temperature in Celsius and wind speed.
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}&current_weather=true"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "TravelGenie/1.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            cw = data.get("current_weather", {})
            return {
                "temperature_c": cw.get("temperature", 20.0),
                "windspeed_kmh": cw.get("windspeed", 10.0),
                "weather_code": cw.get("weathercode", 0)
            }
    except Exception as exc:
        logger.warning(f"Weather lookup fallback triggered: {exc}")
        return {"temperature_c": 21.0, "status": "mild, clear skies (estimated)"}


@cached_tool(ttl_seconds=7200)
def search_romantic_lodging(destination: str, budget_tier: str = "boutique") -> List[Dict[str, Any]]:
    """Searches curated romantic accommodations based on vibe and destination.

    Args:
        destination: Target destination name.
        budget_tier: Tier category like 'boutique', 'luxury', or 'cozy'.

    Returns:
        List of candidate lodging options with nightly rates and key amenities.
    """
    dest_lower = destination.lower()
    if "napa" in dest_lower:
        return [
            {
                "name": "Hotel Yountville",
                "location": "Yountville, Napa Valley",
                "nightly_rate_usd": 650.0,
                "vibe": "Romantic stone cottages, private fireplaces, couples spa",
                "distance_to_dining": "Walking distance to Bouchon & French Laundry"
            },
            {
                "name": "Meadowood Napa Valley",
                "location": "St. Helena, Napa Valley",
                "nightly_rate_usd": 920.0,
                "vibe": "Secluded woodland luxury, on-site forest hiking, Michelin dining",
                "distance_to_dining": "Private 250-acre valley estate"
            },
            {
                "name": "Inn on Randolph",
                "location": "Downtown Napa",
                "nightly_rate_usd": 380.0,
                "vibe": "Intimate historic boutique B&B, private gardens, artisan breakfasts",
                "distance_to_dining": "5-minute walk to downtown tasting rooms"
            },
            {
                "name": "Cedar Gables Inn",
                "location": "Napa Valley",
                "nightly_rate_usd": 260.0,
                "vibe": "Charming historic Victorian, romantic fireplaces, complimentary wine & cheese hour",
                "distance_to_dining": "Walking distance to riverfront bistro dining"
            }
        ]

    return [
        {
            "name": f"Boutique Haven {destination}",
            "location": destination,
            "nightly_rate_usd": 350.0,
            "vibe": "Intimate boutique stay with terrace views",
            "distance_to_dining": "Central location"
        }
    ]


@cached_tool(ttl_seconds=7200)
def search_dining_and_activities(destination: str) -> Dict[str, List[Dict[str, Any]]]:
    """Recommends romantic dining and experiences for couples.

    Args:
        destination: Destination name.

    Returns:
        Dictionary separating dining picks and curated activities.
    """
    dest_lower = destination.lower()
    if "napa" in dest_lower:
        return {
            "dining": [
                {
                    "name": "Bouchon Bistro",
                    "meal": "Dinner",
                    "type": "Classic French Bistro by Thomas Keller",
                    "estimated_cost_for_two_usd": 180.0
                },
                {
                    "name": "Farmstead at Long Meadow Ranch",
                    "meal": "Lunch",
                    "type": "Open-air farm-to-table vineyard dining",
                    "estimated_cost_for_two_usd": 110.0
                },
                {
                    "name": "Ciccio",
                    "meal": "Dinner",
                    "type": "Lively, romantic wood-fired Italian in Yountville",
                    "estimated_cost_for_two_usd": 140.0
                }
            ],
            "activities": [
                {
                    "title": "Schramsberg Vineyards Cave Tasting",
                    "type": "Wine Tasting",
                    "details": "Private candlelit historic cave tour and sparkling wine flight",
                    "cost_for_two_usd": 220.0
                },
                {
                    "title": "Westwood Hills Park Trail Hike",
                    "type": "Hiking",
                    "details": "Scenic 3-mile shaded loop with sweeping panoramic views of Napa Valley",
                    "cost_for_two_usd": 0.0
                },
                {
                    "title": "Frog's Leap Organic Garden & Veranda Tasting",
                    "type": "Wine Tasting",
                    "details": "Relaxed porch tasting overlooking heirloom vegetable gardens & vineyards",
                    "cost_for_two_usd": 150.0
                }
            ]
        }

    return {"dining": [], "activities": []}


def calculate_trip_total(
    lodging_cost: float,
    dining_cost: float,
    activities_cost: float,
    misc_transport_cost: float = 150.0
) -> Dict[str, float]:
    """Calculates comprehensive itemized and total budget figures.

    Args:
        lodging_cost: Total accommodation expenses.
        dining_cost: Total meal and beverage expenses.
        activities_cost: Total excursions and tasting fees.
        misc_transport_cost: Rideshare or rental estimate.

    Returns:
        Structured breakdown with total cost in USD.
    """
    total = lodging_cost + dining_cost + activities_cost + misc_transport_cost
    return {
        "lodging_total_usd": lodging_cost,
        "dining_total_usd": dining_cost,
        "activities_total_usd": activities_cost,
        "transport_total_usd": misc_transport_cost,
        "grand_total_usd": total
    }
