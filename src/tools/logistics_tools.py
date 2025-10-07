"""Specialized tools for travel logistics planning."""

from __future__ import annotations

import json

from langchain_core.tools import tool


@tool("search_flights")
def search_flights(
    destination: str,
    departure_date: str,
    return_date: str,
    travelers: int = 1,
    budget_range: str = "moderate",
) -> str:
    """Search for flight options to a destination.

    Args:
        destination: Destination city/country
        departure_date: Departure date (YYYY-MM-DD format)
        return_date: Return date (YYYY-MM-DD format)
        travelers: Number of travelers
        budget_range: Budget category (budget, moderate, luxury)

    Returns:
        JSON string with flight options and recommendations
    """
    try:
        # Mock flight database - in production, use APIs like:
        # - Amadeus API
        # - Skyscanner API
        # - Google Flights API
        # - Expedia API

        flight_db = {
            "Tokyo": {
                "budget": [
                    {
                        "airline": "AirAsia",
                        "route": "LAX → NRT",
                        "price": "$650-850",
                        "duration": "11h 30m",
                        "stops": "1 stop (Kuala Lumpur)",
                        "booking_tips": "Book 2-3 months ahead, flexible dates save $200+",
                    },
                    {
                        "airline": "Jetstar",
                        "route": "LAX → NRT",
                        "price": "$700-900",
                        "duration": "12h 45m",
                        "stops": "1 stop (Singapore)",
                        "booking_tips": "Red-eye flights cheaper, baggage fees extra",
                    },
                ],
                "moderate": [
                    {
                        "airline": "United Airlines",
                        "route": "LAX → NRT",
                        "price": "$1200-1600",
                        "duration": "11h 15m",
                        "stops": "Nonstop",
                        "booking_tips": "Tuesday departures usually cheaper",
                    },
                    {
                        "airline": "JAL",
                        "route": "LAX → NRT",
                        "price": "$1300-1700",
                        "duration": "11h 30m",
                        "stops": "Nonstop",
                        "booking_tips": "Excellent service, 2 bags included",
                    },
                ],
                "luxury": [
                    {
                        "airline": "ANA",
                        "route": "LAX → NRT",
                        "price": "$3500-5000",
                        "duration": "11h 15m",
                        "stops": "Nonstop",
                        "class": "Business Class",
                        "booking_tips": "Book directly with airline for best seats",
                    }
                ],
            },
            "Paris": {
                "budget": [
                    {
                        "airline": "Norse Atlantic",
                        "route": "LAX → CDG",
                        "price": "$400-600",
                        "duration": "12h 30m",
                        "stops": "Nonstop",
                        "booking_tips": "New low-cost carrier, limited amenities",
                    }
                ],
                "moderate": [
                    {
                        "airline": "Air France",
                        "route": "LAX → CDG",
                        "price": "$800-1200",
                        "duration": "11h 45m",
                        "stops": "Nonstop",
                        "booking_tips": "Good food and service, book 6-8 weeks ahead",
                    }
                ],
            },
            "Rome": {
                "moderate": [
                    {
                        "airline": "Alitalia/ITA Airways",
                        "route": "LAX → FCO",
                        "price": "$900-1300",
                        "duration": "13h 30m",
                        "stops": "Nonstop",
                        "booking_tips": "Book directly, often has sales in January",
                    }
                ]
            },
        }

        # Get flights for destination and budget
        flights = flight_db.get(destination, {}).get(budget_range.lower(), [])

        # Add generic recommendation if no specific data
        if not flights:
            flights = [
                {
                    "airline": "Various Airlines",
                    "route": f"Check Google Flights for {destination}",
                    "price": "Varies by season and booking time",
                    "duration": "Check flight comparison sites",
                    "booking_tips": f"Book 2-8 weeks ahead for {destination}, use flexible dates",
                }
            ]

        # Calculate approximate total cost for all travelers
        total_cost_estimate = "Varies"
        if flights and "price" in flights[0]:
            price_str = flights[0]["price"]
            if "$" in price_str and "-" in price_str:
                try:
                    min_price = int(price_str.split("$")[1].split("-")[0])
                    total_cost_estimate = (
                        f"${min_price * travelers}-{min_price * travelers * 1.5:.0f}"
                    )
                except (ValueError, IndexError, TypeError):
                    pass

        result = {
            "destination": destination,
            "departure_date": departure_date,
            "return_date": return_date,
            "travelers": travelers,
            "budget_range": budget_range,
            "flight_options": flights,
            "total_estimate": total_cost_estimate,
            "booking_recommendations": [
                "Book during weekdays for better prices",
                "Clear cookies/use incognito mode when price comparing",
                "Consider nearby airports for savings",
                "Set price alerts for your preferred dates",
                "Check airline direct websites after finding flights",
            ],
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to search flights: {e}"})


@tool("find_accommodations")
def find_accommodations(
    destination: str,
    checkin_date: str,
    checkout_date: str,
    travelers: int = 1,
    budget_range: str = "moderate",
) -> str:
    """Find accommodation options for travelers.

    Args:
        destination: Destination city
        checkin_date: Check-in date (YYYY-MM-DD)
        checkout_date: Check-out date (YYYY-MM-DD)
        travelers: Number of travelers
        budget_range: Budget category (budget, moderate, luxury)

    Returns:
        JSON with accommodation recommendations
    """
    try:
        # Mock accommodation database - in production use:
        # - Booking.com API
        # - Airbnb API
        # - Hotels.com API
        # - Agoda API

        accommodation_db = {
            "Tokyo": {
                "budget": [
                    {
                        "name": "Khaosan Tokyo Kabuki",
                        "type": "Hostel",
                        "price_per_night": "$25-40",
                        "location": "Asakusa",
                        "rating": 8.1,
                        "amenities": ["Free WiFi", "Common kitchen", "Rooftop terrace"],
                        "notes": "Social atmosphere, great location near temple",
                    },
                    {
                        "name": "Hotel Mystays Haneda",
                        "type": "Business Hotel",
                        "price_per_night": "$60-80",
                        "location": "Near Haneda Airport",
                        "rating": 7.8,
                        "amenities": ["Free airport shuttle", "24h front desk"],
                        "notes": "Convenient for flights, basic but clean",
                    },
                ],
                "moderate": [
                    {
                        "name": "Hotel Gracery Shinjuku",
                        "type": "Hotel",
                        "price_per_night": "$150-220",
                        "location": "Shinjuku",
                        "rating": 8.5,
                        "amenities": [
                            "Central location",
                            "Godzilla head view",
                            "Restaurant",
                        ],
                        "notes": "Perfect location for exploring Tokyo",
                    },
                    {
                        "name": "Richmond Hotel Asakusa",
                        "type": "Hotel",
                        "price_per_night": "$120-180",
                        "location": "Asakusa",
                        "rating": 8.7,
                        "amenities": [
                            "Near Senso-ji",
                            "Excellent breakfast",
                            "Modern rooms",
                        ],
                        "notes": "Great for cultural exploration",
                    },
                ],
                "luxury": [
                    {
                        "name": "The Ritz-Carlton Tokyo",
                        "type": "Luxury Hotel",
                        "price_per_night": "$600-900",
                        "location": "Roppongi",
                        "rating": 9.2,
                        "amenities": ["City views", "Michelin restaurants", "Spa"],
                        "notes": "Ultra-luxury with exceptional service",
                    }
                ],
            },
            "Paris": {
                "budget": [
                    {
                        "name": "Generator Paris",
                        "type": "Hostel",
                        "price_per_night": "$30-50",
                        "location": "Canal Saint-Martin",
                        "rating": 8.3,
                        "amenities": ["Trendy design", "Bar", "Common areas"],
                        "notes": "Hip neighborhood, great for young travelers",
                    }
                ],
                "moderate": [
                    {
                        "name": "Hotel Malte Opera",
                        "type": "Boutique Hotel",
                        "price_per_night": "$180-260",
                        "location": "Opera District",
                        "rating": 8.4,
                        "amenities": [
                            "Historic building",
                            "Central location",
                            "Classic décor",
                        ],
                        "notes": "Traditional Parisian charm",
                    }
                ],
            },
        }

        accommodations = accommodation_db.get(destination, {}).get(
            budget_range.lower(), []
        )

        # Add generic recommendation if no specific data
        if not accommodations:
            accommodations = [
                {
                    "name": f"Various options in {destination}",
                    "type": "Multiple types available",
                    "price_per_night": f"Check Booking.com for current {budget_range} prices",
                    "location": f"{destination} city center",
                    "rating": "Varies",
                    "amenities": ["Check individual listings"],
                    "notes": f"Use hotel comparison sites for {destination} options",
                }
            ]

        result = {
            "destination": destination,
            "checkin_date": checkin_date,
            "checkout_date": checkout_date,
            "travelers": travelers,
            "budget_range": budget_range,
            "accommodations": accommodations,
            "booking_tips": [
                "Book cancellable rates when possible",
                "Check hotel direct websites for deals",
                "Consider location vs price trade-offs",
                "Read recent reviews for accurate expectations",
                "Check included amenities (WiFi, breakfast, etc.)",
            ],
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to find accommodations: {e}"})


@tool("check_visa_requirements")
def check_visa_requirements(
    destination: str, nationality: str = "US", trip_duration: int = 7
) -> str:
    """Check visa requirements for travel.

    Args:
        destination: Destination country/city
        nationality: Traveler's nationality (default: US)
        trip_duration: Length of stay in days

    Returns:
        JSON with visa requirements and travel document info
    """
    try:
        # Mock visa database - in production use:
        # - Official government APIs
        # - VisaHQ API
        # - iVisa API

        visa_requirements = {
            ("US", "Japan"): {
                "visa_required": False,
                "max_stay": 90,
                "requirements": [
                    "Passport valid for duration of stay",
                    "Return ticket",
                    "Sufficient funds",
                ],
                "entry_conditions": "Tourist/business visits under 90 days visa-free",
                "additional_info": "Can extend stay once for additional 90 days",
            },
            ("US", "France"): {
                "visa_required": False,
                "max_stay": 90,
                "requirements": [
                    "Passport valid for 3 months beyond departure",
                    "Return ticket",
                    "Travel insurance recommended",
                ],
                "entry_conditions": "Schengen area - 90 days in 180-day period",
                "additional_info": "Can travel to other Schengen countries",
            },
            ("US", "Italy"): {
                "visa_required": False,
                "max_stay": 90,
                "requirements": [
                    "Passport valid for 3 months beyond departure",
                    "Return ticket",
                    "Travel insurance recommended",
                ],
                "entry_conditions": "Schengen area - 90 days in 180-day period",
                "additional_info": "Can travel to other Schengen countries",
            },
        }

        # Map destinations to countries
        destination_to_country = {
            "Tokyo": "Japan",
            "Japan": "Japan",
            "Paris": "France",
            "France": "France",
            "Rome": "Italy",
            "Italy": "Italy",
            "London": "United Kingdom",
            "UK": "United Kingdom",
        }

        country = destination_to_country.get(destination, destination)
        key = (nationality, country)

        visa_info = visa_requirements.get(
            key,
            {
                "visa_required": "Unknown",
                "max_stay": "Check embassy",
                "requirements": [
                    f"Check {country} embassy website for {nationality} citizens",
                    "Passport validity requirements vary",
                    "Entry conditions depend on purpose of visit",
                ],
                "entry_conditions": f"Verify current requirements for {nationality} → {country}",
                "additional_info": "Requirements can change - verify with official sources",
            },
        )

        # Add trip duration warning if applicable
        warnings = []
        max_stay = visa_info.get("max_stay")
        if isinstance(max_stay, int) and trip_duration > max_stay:
            warnings.append(
                f"⚠️ Your {trip_duration}-day trip exceeds the {visa_info['max_stay']}-day visa-free limit"
            )

        result = {
            "destination": destination,
            "country": country,
            "nationality": nationality,
            "trip_duration": trip_duration,
            "visa_info": visa_info,
            "warnings": warnings,
            "recommended_actions": [
                "Verify requirements with official embassy/consulate",
                "Check passport expiration date",
                "Consider travel insurance",
                "Keep digital and physical copies of documents",
                "Check if transit visa needed for connections",
            ],
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to check visa requirements: {e}"})


@tool("get_local_transport_info")
def get_local_transport_info(destination: str) -> str:
    """Get local transportation information for a destination.

    Args:
        destination: City/destination name

    Returns:
        JSON with local transport options and recommendations
    """
    try:
        transport_info = {
            "Tokyo": {
                "metro_system": {
                    "name": "Tokyo Metro + JR Lines",
                    "coverage": "Extensive - covers entire city",
                    "cost": "¥140-320 per ride, day passes ¥800-1590",
                    "payment": "IC cards (Suica/Pasmo), cash, mobile payment",
                    "tips": "Get IC card at arrival, avoid rush hours (7-9am, 5-7pm)",
                },
                "taxi": {
                    "availability": "Abundant",
                    "cost": "¥410 base + ¥80/280m, expensive for long distances",
                    "payment": "Cash preferred, some accept cards",
                    "tips": "Doors open automatically, no tipping",
                },
                "ride_sharing": {
                    "services": ["JapanTaxi", "GO"],
                    "notes": "Limited compared to Western countries, mostly traditional taxis",
                },
                "walking": {
                    "pedestrian_friendly": "Excellent",
                    "notes": "Very walkable, clear signage, safe",
                },
                "recommendations": [
                    "Buy 3-day Tokyo Metro pass for tourists",
                    "Download Google Maps offline",
                    "Learn basic station names in Japanese",
                ],
            },
            "Paris": {
                "metro_system": {
                    "name": "RATP (Metro + RER + Bus)",
                    "coverage": "Excellent within city, RER for suburbs",
                    "cost": "€1.90 per ride, day pass €7.50",
                    "payment": "Navigo cards, contactless, mobile tickets",
                    "tips": "Validate tickets, keep until exit, watch for pickpockets",
                },
                "taxi": {
                    "availability": "Good, regulated",
                    "cost": "€7-15 for city center trips",
                    "payment": "Cards accepted",
                    "tips": "Use taxi stands or apps like G7",
                },
                "ride_sharing": {
                    "services": ["Uber", "Bolt", "Chauffeur Privé"],
                    "notes": "Widely available, competitive with taxis",
                },
                "walking": {
                    "pedestrian_friendly": "Very good",
                    "notes": "Beautiful walkable districts, respect bike lanes",
                },
                "recommendations": [
                    "Buy weekly Navigo pass if staying 5+ days",
                    "Download Citymapper app",
                    "Walking between nearby attractions is pleasant",
                ],
            },
            "Rome": {
                "metro_system": {
                    "name": "ATAC (Metro + Bus + Tram)",
                    "coverage": "Limited metro, extensive bus network",
                    "cost": "€1.50 per ride, day pass €7",
                    "payment": "Paper tickets, contactless cards",
                    "tips": "Validate tickets, metro has only 3 lines",
                },
                "taxi": {
                    "availability": "Limited, use official taxi stands",
                    "cost": "€10-20 within center",
                    "payment": "Cash preferred, some cards",
                    "tips": "Agree on fare beforehand or ensure meter is on",
                },
                "walking": {
                    "pedestrian_friendly": "Good in historic center",
                    "notes": "Many sites walkable, cobblestone streets, watch traffic",
                },
                "recommendations": [
                    "Walking is best for city center",
                    "Use metro for longer distances",
                    "Buy Roma Pass for transport + attractions",
                ],
            },
        }

        info = transport_info.get(
            destination,
            {
                "general_info": f"Transport information for {destination} not available in database",
                "recommendations": [
                    "Check local tourism websites",
                    "Download city-specific transport apps",
                    "Ask hotel concierge for local advice",
                    "Consider hop-on-hop-off buses for tourists",
                ],
            },
        )

        result = {
            "destination": destination,
            "transport_options": info,
            "general_tips": [
                "Download offline maps before arrival",
                "Keep transport tickets/cards safe",
                "Learn basic local transport etiquette",
                "Consider tourist passes for multiple attractions",
            ],
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to get transport info: {e}"})


@tool("estimate_travel_costs")
def estimate_travel_costs(
    destination: str,
    duration_days: int,
    travelers: int = 1,
    budget_range: str = "moderate",
    travel_style: list[str] | None = None,
) -> str:
    """Estimate total travel costs for a trip.

    Args:
        destination: Travel destination
        duration_days: Length of trip in days
        travelers: Number of travelers
        budget_range: Budget category (budget, moderate, luxury)
        travel_style: List of travel styles affecting costs

    Returns:
        JSON with detailed cost breakdown
    """
    if travel_style is None:
        travel_style = ["cultural"]
    try:
        # Base daily costs per destination and budget level
        daily_costs = {
            "Tokyo": {
                "budget": {
                    "accommodation": 35,
                    "food": 25,
                    "local_transport": 10,
                    "activities": 15,
                    "miscellaneous": 10,
                },
                "moderate": {
                    "accommodation": 120,
                    "food": 50,
                    "local_transport": 20,
                    "activities": 40,
                    "miscellaneous": 25,
                },
                "luxury": {
                    "accommodation": 400,
                    "food": 120,
                    "local_transport": 50,
                    "activities": 100,
                    "miscellaneous": 75,
                },
            },
            "Paris": {
                "budget": {
                    "accommodation": 40,
                    "food": 30,
                    "local_transport": 8,
                    "activities": 20,
                    "miscellaneous": 12,
                },
                "moderate": {
                    "accommodation": 150,
                    "food": 60,
                    "local_transport": 15,
                    "activities": 50,
                    "miscellaneous": 30,
                },
                "luxury": {
                    "accommodation": 500,
                    "food": 150,
                    "local_transport": 40,
                    "activities": 120,
                    "miscellaneous": 90,
                },
            },
            "Rome": {
                "budget": {
                    "accommodation": 35,
                    "food": 25,
                    "local_transport": 7,
                    "activities": 18,
                    "miscellaneous": 10,
                },
                "moderate": {
                    "accommodation": 130,
                    "food": 55,
                    "local_transport": 12,
                    "activities": 45,
                    "miscellaneous": 28,
                },
            },
        }

        # Get daily costs for destination and budget
        dest_costs = daily_costs.get(
            destination, daily_costs["Paris"]
        )  # Default to Paris
        budget_costs = dest_costs.get(budget_range.lower(), dest_costs["moderate"])

        # Calculate base costs
        daily_total = sum(budget_costs.values())
        total_local_cost = daily_total * duration_days * travelers

        # Adjust for travel style
        style_multipliers = {
            "food_focused": 1.2,  # More expensive dining
            "luxury": 1.5,
            "adventure": 1.1,  # Equipment/guides
            "family": 1.3,  # Family-friendly activities cost more
            "business": 0.9,  # Often company-covered
        }

        style_adjustment = 1.0
        for style in travel_style:
            style_adjustment *= style_multipliers.get(style.lower(), 1.0)

        adjusted_local_cost = total_local_cost * style_adjustment

        # Add estimated flight costs (very rough estimates)
        flight_estimates = {
            "Tokyo": {"budget": 700, "moderate": 1300, "luxury": 4000},
            "Paris": {"budget": 500, "moderate": 900, "luxury": 3000},
            "Rome": {"budget": 600, "moderate": 1000, "luxury": 3200},
        }

        flight_cost = (
            flight_estimates.get(destination, flight_estimates["Paris"])[
                budget_range.lower()
            ]
            * travelers
        )

        total_estimated_cost = adjusted_local_cost + flight_cost

        # Create detailed breakdown
        result = {
            "destination": destination,
            "duration_days": duration_days,
            "travelers": travelers,
            "budget_range": budget_range,
            "travel_style": travel_style,
            "cost_breakdown": {
                "daily_costs_per_person": budget_costs,
                "daily_total_per_person": daily_total,
                "local_costs_total": int(adjusted_local_cost),
                "flights_estimate": int(flight_cost),
                "total_trip_cost": int(total_estimated_cost),
            },
            "cost_ranges": {
                "low_estimate": int(total_estimated_cost * 0.8),
                "high_estimate": int(total_estimated_cost * 1.3),
            },
            "money_saving_tips": [
                "Book flights 2-8 weeks in advance",
                "Use public transportation",
                "Eat at local places, not tourist areas",
                "Look for free walking tours and museums",
                "Consider travel passes for multiple attractions",
                "Book accommodation with kitchen for some meals",
            ],
            "budget_warnings": []
            if budget_range != "budget"
            else [
                "Budget travel requires advance planning",
                "Consider hostels or shared accommodations",
                "Street food and local restaurants for meals",
                "Free activities and walking tours",
            ],
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Failed to estimate costs: {e}"})
