"""Specialized tools for travel planning agents."""

from __future__ import annotations

import json
from typing import Any, cast

from langchain_core.tools import tool


@tool("get_destination_info")
def get_destination_info(destination: str, query_type: str = "overview") -> str:
    """Get information about a travel destination.

    Args:
        destination: The destination to search for (e.g., "Tokyo", "Paris", "Rome")
        query_type: Type of information needed:
            - "overview": General destination information
            - "weather": Current weather and seasonal info
            - "attractions": Top attractions and landmarks
            - "culture": Cultural information and local customs

    Returns:
        JSON string with destination information
    """
    try:
        # Mock implementation - in production, this would call real APIs like:
        # - Google Places API
        # - OpenWeatherMap API
        # - TripAdvisor API
        # - Wikipedia API

        destination_data = {
            "Tokyo": {
                "overview": {
                    "country": "Japan",
                    "population": "37.4 million",
                    "timezone": "JST (UTC+9)",
                    "currency": "Japanese Yen (JPY)",
                    "language": "Japanese",
                    "best_months": ["March-May", "September-November"],
                    "description": "Modern metropolis blending traditional culture with cutting-edge technology.",
                },
                "weather": {
                    "current_season": "varies",
                    "avg_temp_range": "5-30°C depending on season",
                    "rainy_season": "June-July",
                    "best_weather": "Spring (March-May) and Fall (September-November)",
                },
                "attractions": [
                    {
                        "name": "Senso-ji Temple",
                        "type": "Cultural",
                        "district": "Asakusa",
                    },
                    {"name": "Tokyo Skytree", "type": "Modern", "district": "Sumida"},
                    {"name": "Meiji Shrine", "type": "Cultural", "district": "Shibuya"},
                    {
                        "name": "Tsukiji Outer Market",
                        "type": "Food",
                        "district": "Tsukiji",
                    },
                ],
                "culture": {
                    "etiquette": [
                        "Remove shoes indoors",
                        "Bow when greeting",
                        "Don't tip",
                    ],
                    "dining": [
                        "Slurp noodles loudly",
                        "Say 'itadakimasu' before eating",
                    ],
                    "transport": ["Stand on left on escalators", "Be quiet on trains"],
                    "customs": [
                        "Business cards with two hands",
                        "Avoid public phone calls",
                    ],
                },
            },
            "Paris": {
                "overview": {
                    "country": "France",
                    "population": "2.2 million",
                    "timezone": "CET (UTC+1)",
                    "currency": "Euro (EUR)",
                    "language": "French",
                    "best_months": ["April-June", "September-October"],
                    "description": "City of Light known for art, fashion, cuisine, and romance.",
                },
                "attractions": [
                    {"name": "Eiffel Tower", "type": "Landmark", "district": "7th"},
                    {"name": "Louvre Museum", "type": "Cultural", "district": "1st"},
                    {"name": "Notre-Dame", "type": "Cultural", "district": "4th"},
                    {"name": "Montmartre", "type": "Cultural", "district": "18th"},
                ],
            },
            "Rome": {
                "overview": {
                    "country": "Italy",
                    "population": "2.8 million",
                    "timezone": "CET (UTC+1)",
                    "currency": "Euro (EUR)",
                    "language": "Italian",
                    "best_months": ["April-June", "September-October"],
                    "description": "Eternal City with ancient history and Renaissance art.",
                },
                "attractions": [
                    {"name": "Colosseum", "type": "Historical", "district": "Celio"},
                    {
                        "name": "Vatican Museums",
                        "type": "Cultural",
                        "district": "Vatican",
                    },
                    {"name": "Trevi Fountain", "type": "Landmark", "district": "Trevi"},
                    {"name": "Roman Forum", "type": "Historical", "district": "Centro"},
                ],
            },
        }

        # Get destination data
        dest_info: dict[str, Any] = cast(
            dict[str, Any],
            destination_data.get(
                destination,
                {
                    "overview": {
                        "description": f"Information about {destination} - contact local tourism office for details.",
                        "note": "This is a mock response. In production, real APIs would provide detailed information.",
                    }
                },
            ),
        )

        # Return requested information type
        if query_type in dest_info:
            result = {
                "destination": destination,
                "type": query_type,
                "data": dest_info[query_type],
            }
        else:
            result = {
                "destination": destination,
                "type": "overview",
                "data": dest_info.get("overview", {}),
            }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to get destination info: {e}"})


@tool("search_restaurants")
def search_restaurants(
    destination: str, cuisine_type: str = "local", dietary_restrictions: str = ""
) -> str:
    """Search for restaurants in a destination.

    Args:
        destination: City/location to search in
        cuisine_type: Type of cuisine (local, italian, japanese, vegetarian, etc.)
        dietary_restrictions: Comma-separated dietary needs (vegetarian, vegan, gluten-free, halal)

    Returns:
        JSON string with restaurant recommendations
    """
    try:
        # Mock restaurant database - in production, use:
        # - Google Places API
        # - Yelp API
        # - Zomato API
        # - OpenTable API

        restaurant_db = {
            "Tokyo": [
                {
                    "name": "Sukiyabashi Jiro",
                    "cuisine": "japanese",
                    "type": "sushi",
                    "price_range": "luxury",
                    "dietary": ["pescatarian"],
                    "district": "Ginza",
                    "rating": 4.9,
                    "specialties": ["Omakase sushi", "Fresh fish"],
                    "notes": "World-famous sushi restaurant, reservations essential",
                },
                {
                    "name": "Ain Soph Ripple",
                    "cuisine": "japanese",
                    "type": "vegan",
                    "price_range": "moderate",
                    "dietary": ["vegan", "vegetarian"],
                    "district": "Shinjuku",
                    "rating": 4.6,
                    "specialties": ["Vegan ramen", "Plant-based cuisine"],
                    "notes": "Popular vegan restaurant with creative dishes",
                },
                {
                    "name": "Kozasa",
                    "cuisine": "japanese",
                    "type": "traditional",
                    "price_range": "budget",
                    "dietary": ["vegetarian-friendly"],
                    "district": "Asakusa",
                    "rating": 4.4,
                    "specialties": ["Tempura", "Traditional Japanese"],
                    "notes": "Family-run restaurant since 1950s",
                },
            ],
            "Paris": [
                {
                    "name": "L'Ami Jean",
                    "cuisine": "french",
                    "type": "bistro",
                    "price_range": "moderate",
                    "dietary": ["omnivore"],
                    "district": "7th",
                    "rating": 4.7,
                    "specialties": ["French bistro classics", "Seasonal menu"],
                    "notes": "Traditional Parisian bistro experience",
                },
                {
                    "name": "Gentle Gourmet",
                    "cuisine": "french",
                    "type": "vegan",
                    "price_range": "moderate",
                    "dietary": ["vegan", "vegetarian"],
                    "district": "11th",
                    "rating": 4.5,
                    "specialties": ["Vegan French cuisine", "Plant-based desserts"],
                    "notes": "Upscale vegan dining",
                },
            ],
            "Rome": [
                {
                    "name": "Da Enzo al 29",
                    "cuisine": "italian",
                    "type": "trattoria",
                    "price_range": "moderate",
                    "dietary": ["omnivore", "vegetarian-options"],
                    "district": "Trastevere",
                    "rating": 4.8,
                    "specialties": ["Cacio e Pepe", "Roman classics"],
                    "notes": "Authentic Roman trattoria, no reservations",
                },
                {
                    "name": "Il Margutta RistorArte",
                    "cuisine": "italian",
                    "type": "vegetarian",
                    "price_range": "moderate",
                    "dietary": ["vegetarian", "vegan-options"],
                    "district": "Centro",
                    "rating": 4.6,
                    "specialties": ["Vegetarian Italian", "Art gallery restaurant"],
                    "notes": "First vegetarian restaurant in Rome",
                },
            ],
        }

        restaurants: list[dict[str, Any]] = restaurant_db.get(destination, [])

        # Filter by dietary restrictions
        dietary_list = [
            d.strip().lower() for d in dietary_restrictions.split(",") if d.strip()
        ]
        if dietary_list:
            filtered: list[dict[str, Any]] = []
            for restaurant in restaurants:
                restaurant_dietary = [d.lower() for d in restaurant["dietary"]]
                if any(
                    diet in restaurant_dietary
                    or f"{diet}-friendly" in restaurant_dietary
                    for diet in dietary_list
                ):
                    filtered.append(restaurant)
            restaurants = filtered

        # Filter by cuisine type if not 'local'
        if cuisine_type.lower() != "local":
            restaurants = [
                r
                for r in restaurants
                if cuisine_type.lower() in r["cuisine"].lower()
                or cuisine_type.lower() in r["type"].lower()
            ]

        result = {
            "destination": destination,
            "cuisine_type": cuisine_type,
            "dietary_restrictions": dietary_restrictions,
            "restaurants": restaurants[:5],  # Limit to top 5
            "total_found": len(restaurants),
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to search restaurants: {e}"})


@tool("get_travel_distances")
def get_travel_distances(origin: str, destinations: list[str]) -> str:
    """Get travel distances and times between locations.

    Args:
        origin: Starting location
        destinations: List of destination locations

    Returns:
        JSON with distance/time information
    """
    try:
        # Mock distance data - in production, use Google Maps Distance Matrix API

        mock_distances = {
            ("Tokyo", "Kyoto"): {
                "distance": "476 km",
                "time": "2h 15m by train",
                "cost": "¥13,000",
            },
            ("Tokyo", "Osaka"): {
                "distance": "515 km",
                "time": "2h 30m by train",
                "cost": "¥13,500",
            },
            ("Paris", "London"): {
                "distance": "344 km",
                "time": "2h 30m by train",
                "cost": "€80-200",
            },
            ("Paris", "Amsterdam"): {
                "distance": "431 km",
                "time": "3h 20m by train",
                "cost": "€35-100",
            },
            ("Rome", "Florence"): {
                "distance": "272 km",
                "time": "1h 30m by train",
                "cost": "€25-45",
            },
            ("Rome", "Naples"): {
                "distance": "225 km",
                "time": "1h 10m by train",
                "cost": "€15-35",
            },
        }

        results = []
        for destination in destinations:
            key = (origin, destination)
            reverse_key = (destination, origin)

            if key in mock_distances:
                data = mock_distances[key]
            elif reverse_key in mock_distances:
                data = mock_distances[reverse_key]
            else:
                data = {
                    "distance": "Unknown",
                    "time": "Check local transport",
                    "cost": "Varies",
                }

            results.append({"from": origin, "to": destination, **data})

        return json.dumps({"origin": origin, "travel_info": results}, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to get travel distances: {e}"})


@tool("check_weather_forecast")
def check_weather_forecast(destination: str, travel_dates: str) -> str:
    """Get weather forecast for travel dates.

    Args:
        destination: Travel destination
        travel_dates: Date range in format "YYYY-MM-DD to YYYY-MM-DD"

    Returns:
        JSON with weather forecast information
    """
    try:
        # Mock weather data - in production, use OpenWeatherMap API

        weather_patterns = {
            "Tokyo": {
                "spring": {
                    "temp": "15-25°C",
                    "condition": "mild, occasional rain",
                    "clothing": "layers",
                },
                "summer": {
                    "temp": "25-35°C",
                    "condition": "hot and humid",
                    "clothing": "light, breathable",
                },
                "autumn": {
                    "temp": "15-25°C",
                    "condition": "cool and pleasant",
                    "clothing": "layers",
                },
                "winter": {
                    "temp": "5-15°C",
                    "condition": "cold and dry",
                    "clothing": "warm layers",
                },
            },
            "Paris": {
                "spring": {
                    "temp": "10-20°C",
                    "condition": "mild, frequent rain",
                    "clothing": "light jacket, umbrella",
                },
                "summer": {
                    "temp": "18-25°C",
                    "condition": "warm, occasional rain",
                    "clothing": "casual summer",
                },
                "autumn": {
                    "temp": "10-18°C",
                    "condition": "cool, rainy",
                    "clothing": "jacket, layers",
                },
                "winter": {
                    "temp": "2-8°C",
                    "condition": "cold, occasional snow",
                    "clothing": "winter coat",
                },
            },
            "Rome": {
                "spring": {
                    "temp": "15-23°C",
                    "condition": "pleasant, some rain",
                    "clothing": "light layers",
                },
                "summer": {
                    "temp": "23-30°C",
                    "condition": "hot and dry",
                    "clothing": "summer clothes",
                },
                "autumn": {
                    "temp": "15-23°C",
                    "condition": "mild, some rain",
                    "clothing": "layers",
                },
                "winter": {
                    "temp": "8-15°C",
                    "condition": "cool, occasional rain",
                    "clothing": "jacket",
                },
            },
        }

        # Determine season from current date (simplified)
        from datetime import datetime

        current_month = datetime.now().month

        if 3 <= current_month <= 5:
            season = "spring"
        elif 6 <= current_month <= 8:
            season = "summer"
        elif 9 <= current_month <= 11:
            season = "autumn"
        else:
            season = "winter"

        weather_data = weather_patterns.get(
            destination,
            {
                season: {
                    "temp": "Varies",
                    "condition": "Check local weather",
                    "clothing": "Dress appropriately",
                }
            },
        )

        forecast = {
            "destination": destination,
            "travel_dates": travel_dates,
            "season": season,
            "forecast": weather_data[season],
            "recommendations": [
                f"Pack {weather_data[season]['clothing']}",
                f"Expect {weather_data[season]['condition']} conditions",
                "Check updated forecast closer to travel date",
            ],
        }

        return json.dumps(forecast, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to get weather forecast: {e}"})
