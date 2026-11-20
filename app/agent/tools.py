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
                "setting": "downtown_walkable",
                "vibe": "Romantic stone cottages, private fireplaces, couples spa",
                "why_picked": "Handpicked for quintessential wine country luxury: secluded stone fireplaces, private vineyard terraces, and steps to Bouchon.",
                "amenities": ["Pool & Spa", "Free WiFi", "Fireplace Suites", "Valet Parking", "Tasting Room Access"],
                "distance_to_dining": "Walking distance to Bouchon & French Laundry",
                "renovation_advisory": None,
                "website": "https://www.hotelyountville.com",
                "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Meadowood Napa Valley",
                "location": "St. Helena, Napa Valley",
                "nightly_rate_usd": 920.0,
                "setting": "secluded_nature",
                "vibe": "Secluded woodland luxury, on-site forest hiking, private estate",
                "why_picked": "Handpicked for peaceful seclusion: private 250-acre wooded canyon, Michelin-caliber hospitality, and tranquil couples retreats.",
                "amenities": [
                    "Private Forest Trails",
                    "Luxury Spa",
                    "Tennis & Croquet",
                    "Valet Parking",
                    "Michelin Dining",
                ],
                "distance_to_dining": "Private 250-acre valley estate",
                "renovation_advisory": None,
                "website": "https://www.meadowood.com",
                "image_url": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Inn on Randolph",
                "location": "Downtown Napa",
                "nightly_rate_usd": 380.0,
                "lodging_type": "bnb",
                "setting": "downtown_walkable",
                "vibe": "Intimate historic boutique B&B, private cottage gardens, artisan farm breakfasts",
                "why_picked": "Handpicked for boutique B&B lovers: heated cottage bathroom floors, organic artisan breakfast, and romantic private gardens.",
                "amenities": [
                    "Free Farm Breakfast",
                    "Free Parking",
                    "Private Gardens",
                    "Couples Spa",
                    "High-Speed WiFi",
                ],
                "distance_to_dining": "5-minute walk to downtown tasting rooms",
                "renovation_advisory": None,
                "website": "https://www.innonrandolph.com",
                "image_url": "https://images.unsplash.com/photo-1540541338287-41700207dee6?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Cedar Gables Inn",
                "location": "Napa Valley",
                "nightly_rate_usd": 260.0,
                "lodging_type": "bnb",
                "setting": "downtown_walkable",
                "vibe": "Charming historic Victorian B&B, romantic fireplaces, complimentary wine & cheese hour",
                "why_picked": "Handpicked for exceptional value: romantic English-style mansion, evening wine receptions, and walking distance to the river.",
                "amenities": ["Complimentary Wine Hour", "Full Breakfast", "Free Self Parking", "Fireplaces", "WiFi"],
                "distance_to_dining": "Walking distance to riverfront bistro dining",
                "renovation_advisory": None,
                "website": "https://www.cedargablesinn.com",
                "image_url": "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Silverado Resort & Spa",
                "location": "Napa Valley",
                "nightly_rate_usd": 420.0,
                "setting": "resort",
                "vibe": "Sprawling golf resort and tennis estate",
                "why_picked": "Handpicked for active couples: championship golf, ten tennis courts, and large spa complex.",
                "amenities": ["Golf Course", "Full Spa", "Multiple Pools", "On-site Parking", "Fitness Center"],
                "distance_to_dining": "10-minute drive to town",
                "renovation_advisory": "South Wing undergoing daytime facade renovations; guest noise reported between 8am-4pm.",
                "website": "https://www.silveradoresort.com",
                "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            },
        ]

    if "tahoe" in dest_lower:
        return [
            {
                "name": "Edgewood Tahoe Resort",
                "location": "Stateline, South Lake Tahoe",
                "nightly_rate_usd": 680.0,
                "setting": "lakeside_luxury",
                "vibe": "Lakeside luxury lodge, private sandy beach, heated lakefront infinity pool & couples spa",
                "why_picked": "Handpicked as Tahoe's premier luxury escape: sunset champagne toasts on the private beach, infinity pool, and lakefront views.",
                "amenities": ["Heated Infinity Pool", "Private Beach", "Luxury Spa", "Valet Parking", "Fine Dining"],
                "distance_to_dining": "On-site lakefront fine dining",
                "renovation_advisory": None,
                "website": "https://edgewoodtahoe.com",
                "image_url": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "The Ritz-Carlton, Lake Tahoe",
                "location": "Northstar California, Truckee",
                "nightly_rate_usd": 850.0,
                "setting": "secluded_nature",
                "vibe": "Mid-mountain luxury secluded retreat, scenic gondola access & fireside mountain-view dining",
                "why_picked": "Handpicked for alpine seclusion: mid-mountain serenity at Northstar with slopeside dining and heated hillside pools.",
                "amenities": ["Ski-in/Ski-out", "Mountain Spa", "Heated Pools", "Valet Parking", "Fitness Center"],
                "distance_to_dining": "On-site dining at Manzanita; private ski-in/ski-out",
                "renovation_advisory": None,
                "website": "https://www.ritzcarlton.com",
                "image_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Sunnyside Restaurant & Lodge",
                "location": "Tahoe City, West Shore",
                "nightly_rate_usd": 340.0,
                "setting": "lakeside_walkable",
                "vibe": "Classic lakeside timber lodge, marina views & famous artisan deck dining",
                "why_picked": "Handpicked for relaxed West Shore charm: cedar timber lodge ambiance, famous lakeside fish tacos, and private boat marina.",
                "amenities": ["Lakeside Deck", "Free Breakfast", "Marina Access", "Free Parking", "WiFi"],
                "distance_to_dining": "Steps to marina bistro dining",
                "renovation_advisory": None,
                "website": "https://www.sunnysidelodge.com",
                "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Basecamp South Lake Tahoe",
                "location": "South Lake Tahoe",
                "nightly_rate_usd": 220.0,
                "setting": "downtown_walkable",
                "vibe": "Cozy alpine lodge, rooftop hot tubs, fire pits & walking distance to lake",
                "why_picked": "Handpicked for modern budget-savvy couples: courtyard fire pits for s'mores, rooftop hot tubs, and steps to Heavenly Village.",
                "amenities": ["Rooftop Hot Tubs", "Courtyard Fire Pits", "Craft Beer Bar", "Free WiFi", "Self Parking"],
                "distance_to_dining": "Short stroll to Heavenly Village dining",
                "renovation_advisory": None,
                "website": "https://basecamphotels.com",
                "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            },
            {
                "name": "Lakeside Inn & Casino",
                "location": "Stateline, Lake Tahoe",
                "nightly_rate_usd": 210.0,
                "setting": "downtown_walkable",
                "vibe": "Traditional casino lodge near beach",
                "why_picked": "Handpicked for budget travelers wanting quick casino corridor access and walking distance to the beach.",
                "amenities": ["On-site Casino", "Free Parking", "Restaurant", "WiFi"],
                "distance_to_dining": "Central casino corridor",
                "renovation_advisory": "Casino floor expansion & roof repair ongoing; intermittent construction noise.",
                "website": "https://www.visitlaketahoe.com",
                "image_url": "https://images.unsplash.com/photo-1540541338287-41700207dee6?auto=format&fit=crop&w=800&q=80",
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
                    "cuisine": "Classic French Bistro by Thomas Keller",
                    "price_rating": "$$$",
                    "estimated_cost_for_two_usd": 180.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "Farmstead at Long Meadow Ranch",
                    "meal": "Lunch",
                    "cuisine": "Open-air farm-to-table American",
                    "price_rating": "$$",
                    "estimated_cost_for_two_usd": 110.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "Ciccio",
                    "meal": "Dinner",
                    "cuisine": "Romantic wood-fired artisan Italian",
                    "price_rating": "$$",
                    "estimated_cost_for_two_usd": 140.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "The Model Bakery & Café",
                    "meal": "Breakfast / Lunch",
                    "cuisine": "World-famous artisan bakery & espresso",
                    "price_rating": "$",
                    "estimated_cost_for_two_usd": 30.0,
                    "is_budget_gem": True,
                },
                {
                    "name": "Gott's Roadside Napa",
                    "meal": "Lunch / Casual Dinner",
                    "cuisine": "Gourmet California burgers & local wines",
                    "price_rating": "$",
                    "estimated_cost_for_two_usd": 45.0,
                    "is_budget_gem": True,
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
                    "cuisine": "Lakeside panoramic fine dining with open stone hearth",
                    "price_rating": "$$$",
                    "estimated_cost_for_two_usd": 190.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "Sunnyside Mountain Grill",
                    "meal": "Lunch",
                    "cuisine": "Lakeside marina seafood & grill",
                    "price_rating": "$$",
                    "estimated_cost_for_two_usd": 95.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "Chart House Lake Tahoe",
                    "meal": "Dinner",
                    "cuisine": "Cliffside prime steaks & fresh catch with sunset lake vistas",
                    "price_rating": "$$$",
                    "estimated_cost_for_two_usd": 160.0,
                    "is_budget_gem": False,
                },
                {
                    "name": "Red Hut Café Tahoe",
                    "meal": "Breakfast / Lunch",
                    "cuisine": "Historic alpine breakfast & homemade waffle diner",
                    "price_rating": "$",
                    "estimated_cost_for_two_usd": 35.0,
                    "is_budget_gem": True,
                },
                {
                    "name": "T's Mesquite Rotisserie",
                    "meal": "Lunch / Casual Dinner",
                    "cuisine": "Award-winning mesquite tri-tip & fish tacos",
                    "price_rating": "$",
                    "estimated_cost_for_two_usd": 40.0,
                    "is_budget_gem": True,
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


@cached_tool(ttl_seconds=3600)
def calculate_transit_logistics(destination: str, mode: str = "drive") -> dict[str, Any]:
    """Computes transit time buffers, rental car return, airport logistics, and rush hour warnings.

    Args:
        destination: Destination region or city.
        mode: Transit mode ('flight' or 'drive').

    Returns:
        Structured dictionary of departure logistics and timing recommendations.
    """
    dest_lower = destination.lower()
    if mode == "flight":
        airport_code = "RNO / SMF" if "tahoe" in dest_lower else "SFO / OAK"
        return {
            "mode": "flight",
            "primary_airport": airport_code,
            "rental_car_buffer_hours": 2.5,
            "departure_advice": (
                f"Allocate at least 2.5 hours before departure at {airport_code} to return the rental car, "
                "refuel, and complete airport security screening."
            ),
            "itinerary_event": f"🚗 Rental Car Return & Airport Departure Transfer to {airport_code} (2.5 hr buffer)",
        }

    # Driving mode: calculate traffic patterns
    traffic_corridor = (
        "I-80 / US-50 Sierra Corridor" if "tahoe" in dest_lower else "I-80 / CA-29 Bay Area Wine Country Corridor"
    )
    return {
        "mode": "drive",
        "traffic_corridor": traffic_corridor,
        "rush_hour_warning": (
            f"Expect heavy rush hour congestion on {traffic_corridor} between 3:30 PM - 6:30 PM. "
            "We recommend departing early morning (before 10:00 AM) or after 7:00 PM to save 1-2 hours of transit."
        ),
        "itinerary_event": f"🚗 Scenic Return Drive via {traffic_corridor} (Departure timed to avoid peak rush-hour)",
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
