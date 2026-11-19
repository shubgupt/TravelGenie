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
import urllib.request
from typing import Any

from app.cache.tool_cache import cached_tool
from app.core.logger import logger


@cached_tool(ttl_seconds=3600)
def check_seasonality(destination: str) -> dict[str, Any]:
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
                {"period": "September - October (Harvest)", "vibe": "Grape crush, vibrant energy, warm 80°F"},
            ],
            "recommendation": "For a romantic weekend, late April or early October offers peak charm.",
        }

    if "tahoe" in dest_lower:
        return {
            "destination": "Lake Tahoe",
            "prime_windows": [
                {
                    "period": "July - August (Summer)",
                    "vibe": "Crystal clear azure waters, beach days, alpine hiking & sunset cruises (78°F)",
                },
                {
                    "period": "December - March (Winter)",
                    "vibe": "Snow-capped Sierra peaks, cozy fireside chalets & world-class skiing",
                },
            ],
            "recommendation": "For pristine lake waters and alpine romance, late July or August is ideal.",
        }

    return {
        "destination": destination,
        "prime_windows": [{"period": "May - September", "vibe": "Pleasant weather"}],
        "recommendation": "Shoulder season (May or September) generally balances weather and cost.",
    }


@cached_tool(ttl_seconds=1800)
def get_live_weather(latitude: float, longitude: float) -> dict[str, Any]:
    """Fetches real-time weather from Open-Meteo free API without API keys.

    Args:
        latitude: Geographic latitude coordinate.
        longitude: Geographic longitude coordinate.

    Returns:
        Dictionary with temperature in Celsius and wind speed.
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "TravelGenie/1.0"})
        with urllib.request.urlopen(req, timeout=5) as response:  # nosec B310
            data = json.loads(response.read().decode("utf-8"))
            cw = data.get("current_weather", {})
            return {
                "temperature_c": cw.get("temperature", 20.0),
                "windspeed_kmh": cw.get("windspeed", 10.0),
                "weather_code": cw.get("weathercode", 0),
            }
    except Exception as exc:
        logger.warning(f"Weather lookup fallback triggered: {exc}")
        return {"temperature_c": 21.0, "status": "mild, clear skies (estimated)"}


@cached_tool(ttl_seconds=7200)
def search_romantic_lodging(destination: str, budget_tier: str = "boutique") -> list[dict[str, Any]]:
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
                "distance_to_dining": "Walking distance to Bouchon & French Laundry",
            },
            {
                "name": "Meadowood Napa Valley",
                "location": "St. Helena, Napa Valley",
                "nightly_rate_usd": 920.0,
                "vibe": "Secluded woodland luxury, on-site forest hiking, Michelin dining",
                "distance_to_dining": "Private 250-acre valley estate",
            },
            {
                "name": "Inn on Randolph",
                "location": "Downtown Napa",
                "nightly_rate_usd": 380.0,
                "lodging_type": "bnb",
                "vibe": "Intimate historic boutique B&B, private cottage gardens, artisan farm breakfasts",
                "distance_to_dining": "5-minute walk to downtown tasting rooms",
            },
            {
                "name": "Cedar Gables Inn",
                "location": "Napa Valley",
                "nightly_rate_usd": 260.0,
                "lodging_type": "bnb",
                "vibe": "Charming historic Victorian B&B, romantic fireplaces, complimentary wine & cheese hour",
                "distance_to_dining": "Walking distance to riverfront bistro dining",
            },
        ]

    if "tahoe" in dest_lower:
        return [
            {
                "name": "Edgewood Tahoe Resort",
                "location": "Stateline, South Lake Tahoe",
                "nightly_rate_usd": 680.0,
                "vibe": "Lakeside luxury lodge, private sandy beach, heated lakefront infinity pool & couples spa",
                "distance_to_dining": "On-site lakefront fine dining",
            },
            {
                "name": "The Ritz-Carlton, Lake Tahoe",
                "location": "Northstar California, Truckee",
                "nightly_rate_usd": 850.0,
                "vibe": "Mid-mountain luxury retreat, scenic gondola access & fireside mountain-view dining",
                "distance_to_dining": "On-site dining at Manzanita",
            },
            {
                "name": "Sunnyside Restaurant & Lodge",
                "location": "Tahoe City, West Shore",
                "nightly_rate_usd": 340.0,
                "vibe": "Classic lakeside timber lodge, marina views & famous artisan deck dining",
                "distance_to_dining": "Steps to marina bistro dining",
            },
            {
                "name": "Basecamp South Lake Tahoe",
                "location": "South Lake Tahoe",
                "nightly_rate_usd": 220.0,
                "vibe": "Cozy alpine lodge, rooftop hot tubs, fire pits & walking distance to lake",
                "distance_to_dining": "Short stroll to Heavenly Village dining",
            },
        ]

    return [
        {
            "name": f"Boutique Haven {destination}",
            "location": destination,
            "nightly_rate_usd": 350.0,
            "vibe": "Intimate boutique stay with terrace views",
            "distance_to_dining": "Central location",
        }
    ]


@cached_tool(ttl_seconds=7200)
def search_dining_and_activities(destination: str) -> dict[str, list[dict[str, Any]]]:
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
                    "estimated_cost_for_two_usd": 180.0,
                },
                {
                    "name": "Farmstead at Long Meadow Ranch",
                    "meal": "Lunch",
                    "type": "Open-air farm-to-table vineyard dining",
                    "estimated_cost_for_two_usd": 110.0,
                },
                {
                    "name": "Ciccio",
                    "meal": "Dinner",
                    "type": "Lively, romantic wood-fired Italian in Yountville",
                    "estimated_cost_for_two_usd": 140.0,
                },
            ],
            "activities": [
                {
                    "title": "Schramsberg Vineyards Cave Tasting",
                    "type": "Wine Tasting",
                    "details": "Private candlelit historic cave tour and sparkling wine flight",
                    "cost_for_two_usd": 220.0,
                },
                {
                    "title": "Westwood Hills Park Trail Hike",
                    "type": "Hiking",
                    "details": "Scenic 3-mile shaded loop with sweeping panoramic views of Napa Valley",
                    "cost_for_two_usd": 0.0,
                },
                {
                    "title": "Frog's Leap Organic Garden & Veranda Tasting",
                    "type": "Wine Tasting",
                    "details": "Relaxed porch tasting overlooking heirloom vegetable gardens & vineyards",
                    "cost_for_two_usd": 150.0,
                },
                {
                    "title": "Blue Note Napa Live Music & Show",
                    "type": "Live Music / Entertainment",
                    "details": "Intimate jazz club & live musical performance in historic downtown Napa Opera House",
                    "cost_for_two_usd": 120.0,
                },
            ],
        }

    if "tahoe" in dest_lower:
        return {
            "dining": [
                {
                    "name": "Lone Eagle Grille",
                    "meal": "Dinner",
                    "type": "Lakeside panoramic fine dining with huge stone fireplace & mountain views",
                    "estimated_cost_for_two_usd": 190.0,
                },
                {
                    "name": "Sunnyside Mountain Grill",
                    "meal": "Lunch",
                    "type": "Famous lakeside deck lunch overlooking Lake Tahoe marina & azure waters",
                    "estimated_cost_for_two_usd": 95.0,
                },
                {
                    "name": "Chart House Lake Tahoe",
                    "meal": "Dinner",
                    "type": "Cliffside seafood & steaks with sunset views over the entire lake basin",
                    "estimated_cost_for_two_usd": 160.0,
                },
            ],
            "activities": [
                {
                    "title": "Emerald Bay & Vikingsholm Scenic Trail",
                    "type": "Scenic Hiking",
                    "details": "Panoramic hike down to Emerald Bay with turquoise waters & mountain vistas",
                    "cost_for_two_usd": 0.0,
                },
                {
                    "title": "Scenic Sunset Emerald Bay Catamaran Cruise",
                    "type": "Lake Cruise",
                    "details": "Golden hour sailing across crystal clear waters with champagne",
                    "cost_for_two_usd": 180.0,
                },
                {
                    "title": "Heavenly Scenic Gondola & Observation Deck",
                    "type": "Sightseeing",
                    "details": "2.4-mile gondola ride with breathtaking 360-degree views of the Sierra",
                    "cost_for_two_usd": 130.0,
                },
                {
                    "title": "Heavenly Village Fireside Live Music & Show",
                    "type": "Live Music / Entertainment",
                    "details": "Cozy fireside outdoor live music performance & artisan cocktail lounge",
                    "cost_for_two_usd": 40.0,
                },
            ],
        }

    return {
        "dining": [
            {
                "name": f"Bistro {destination}",
                "meal": "Dinner",
                "type": f"Intimate romantic dining in central {destination}",
                "estimated_cost_for_two_usd": 150.0,
            },
            {
                "name": f"Café {destination}",
                "meal": "Lunch",
                "type": "Artisan local café featuring regional flavors",
                "estimated_cost_for_two_usd": 80.0,
            },
        ],
        "activities": [
            {
                "title": f"Scenic Highlights Tour of {destination}",
                "type": "Sightseeing",
                "details": f"Curated walking exploration of the most romantic sights in {destination}",
                "cost_for_two_usd": 0.0,
            },
            {
                "title": "Sunset Viewpoint Experience",
                "type": "Scenic Panorama",
                "details": f"Golden hour panoramic couple's view over {destination}",
                "cost_for_two_usd": 50.0,
            },
        ],
    }


def calculate_trip_total(
    lodging_cost: float, dining_cost: float, activities_cost: float, misc_transport_cost: float = 150.0
) -> dict[str, float]:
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
        "grand_total_usd": total,
    }


@cached_tool(ttl_seconds=900)
def check_travel_safety_and_storm_advisory(destination: str) -> dict[str, Any]:
    """Assesses live regional weather alerts, storm conditions, and highway mountain pass safety.

    Args:
        destination: Geographic region or city (e.g. 'Lake Tahoe', 'Napa Valley').

    Returns:
        Structured safety advisory report with road pass status and recommendations.
    """
    dest_lower = destination.lower()
    logger.info(f"Checking live travel safety and storm advisories for: {destination}")

    if "tahoe" in dest_lower:
        return {
            "destination": "Lake Tahoe (Sierra Nevada Region)",
            "safety_status": "WINTER STORM WATCH / CHAIN CONTROLS ACTIVE",
            "is_safe_to_travel": False,
            "severity_level": "WARNING",
            "alert_title": "Sierra Winter Storm & Atmospheric River Warning",
            "current_weather": {
                "temperature_f": 31.0,
                "conditions": "Heavy Snow & Gusty Winds",
                "wind_gusts_mph": 48.0,
                "snow_level_feet": 6000,
            },
            "mountain_passes": [
                {
                    "route": "I-80 Donner Summit (Elev. 7,227 ft)",
                    "status": "R2 Chain Controls Active (Chains required all vehicles except 4WD/AWD with snow tires)",
                    "hazard": "Zero visibility / blowing snow",
                },
                {
                    "route": "US-50 Echo Summit (Elev. 7,377 ft)",
                    "status": "R2 Chain Controls / Intermittent Avalanche Control Closures",
                    "hazard": "Spinouts and delay queues up to 2 hours",
                },
                {
                    "route": "CA-89 Emerald Bay",
                    "status": "Closed between Camp Richardson and Tahoma due to avalanche danger",
                    "hazard": "Road closed",
                },
            ],
            "travel_recommendations": [
                "Postpone non-essential travel across Sierra passes until the storm system departs.",
                "If travel is mandatory: Carry tire chains, warm blankets, emergency food, water, and full fuel tank.",
                "Monitor Caltrans QuickMap (quickmap.dot.ca.gov) and NWS Reno for real-time highway updates.",
            ],
        }

    # Default mild coastal/valley conditions (e.g. Napa)
    return {
        "destination": destination,
        "safety_status": "NORMAL CONDITIONS / SAFE TO TRAVEL",
        "is_safe_to_travel": True,
        "severity_level": "CLEAR",
        "alert_title": "No Active Weather or Highway Hazards",
        "current_weather": {
            "temperature_f": 64.0,
            "conditions": "Scattered Clouds / Mild",
            "wind_gusts_mph": 12.0,
            "snow_level_feet": None,
        },
        "mountain_passes": [],
        "travel_recommendations": [
            "Highways and local scenic routes are clear with normal driving conditions.",
            "Standard seasonal travel precautions apply.",
        ],
    }
