"""Itinerary-specific tools for route optimization, scheduling, and activity planning."""

from __future__ import annotations

from typing import Any, cast

from langchain_core.tools import tool


@tool
def optimize_route(
    locations: list[dict[str, Any]], start_point: str | None = None
) -> str:
    """Optimize travel route between multiple locations to minimize travel time.

    Args:
        locations: List of locations with coordinates or addresses
        start_point: Starting location for the route optimization

    Returns:
        Optimized route with travel times and distances
    """
    try:
        # Mock route optimization logic
        # In production, would use Google Maps API, GraphHopper, or similar

        if not locations:
            return "No locations provided for route optimization."

        # Simulate route optimization results
        optimized_data = {
            "Rome": {
                "route": [
                    "Colosseum",
                    "Roman Forum",
                    "Palatine Hill",
                    "Capitoline Museums",
                    "Pantheon",
                    "Trevi Fountain",
                ],
                "total_time": "6 hours",
                "walking_distance": "8.5 km",
                "transport_recommendations": "Metro Line B to Colosseo, then walk between sites",
                "time_estimates": {
                    "Colosseum to Roman Forum": "10 min walk",
                    "Roman Forum to Palatine Hill": "5 min walk",
                    "Palatine Hill to Capitoline": "15 min walk",
                    "Capitoline to Pantheon": "20 min walk",
                    "Pantheon to Trevi Fountain": "10 min walk",
                },
            },
            "Paris": {
                "route": [
                    "Louvre Museum",
                    "Tuileries Garden",
                    "Place Vendôme",
                    "Opéra Garnier",
                    "Galeries Lafayette",
                    "Champs-Élysées",
                ],
                "total_time": "7 hours",
                "walking_distance": "6.2 km",
                "transport_recommendations": "Metro Line 1 to Palais-Royal, then walk",
                "time_estimates": {
                    "Louvre to Tuileries": "5 min walk",
                    "Tuileries to Place Vendôme": "10 min walk",
                    "Place Vendôme to Opéra": "8 min walk",
                    "Opéra to Galeries Lafayette": "3 min walk",
                    "Galeries Lafayette to Champs-Élysées": "15 min Metro",
                },
            },
            "Tokyo": {
                "route": [
                    "Senso-ji Temple",
                    "Tokyo Skytree",
                    "Tsukiji Outer Market",
                    "Imperial Palace East Gardens",
                    "Ginza",
                ],
                "total_time": "8 hours",
                "walking_distance": "4.8 km + trains",
                "transport_recommendations": "JR Yamanote Line + Tokyo Metro",
                "time_estimates": {
                    "Senso-ji to Skytree": "10 min walk",
                    "Skytree to Tsukiji": "30 min train",
                    "Tsukiji to Imperial Palace": "20 min train + walk",
                    "Imperial Palace to Ginza": "15 min walk",
                },
            },
            "Barcelona": {
                "route": [
                    "Sagrada Família",
                    "Park Güell",
                    "Casa Batlló",
                    "Las Ramblas",
                    "Gothic Quarter",
                    "Picasso Museum",
                ],
                "total_time": "9 hours",
                "walking_distance": "7.1 km + metro",
                "transport_recommendations": "Metro Lines 2, 3, and 4",
                "time_estimates": {
                    "Sagrada Família to Park Güell": "25 min metro + walk",
                    "Park Güell to Casa Batlló": "30 min metro",
                    "Casa Batlló to Las Ramblas": "15 min walk",
                    "Las Ramblas to Gothic Quarter": "5 min walk",
                    "Gothic Quarter to Picasso Museum": "10 min walk",
                },
            },
        }

        # Find the most relevant city data
        location_names = [
            loc.get("name", "") if isinstance(loc, dict) else str(loc)
            for loc in locations
        ]
        city_key = None

        for city in optimized_data.keys():
            if any(city.lower() in name.lower() for name in location_names):
                city_key = city
                break

        if city_key:
            route_info: dict[str, Any] = optimized_data[city_key]
            result = f"""OPTIMIZED ROUTE FOR {city_key.upper()}:

Route Order: {' → '.join(route_info['route'])}
Total Duration: {route_info['total_time']}
Walking Distance: {route_info['walking_distance']}
Transport: {route_info['transport_recommendations']}

Time Estimates:"""

            for segment, time_est in route_info["time_estimates"].items():
                result += f"\n• {segment}: {time_est}"

            result += """

OPTIMIZATION NOTES:
- Route minimizes backtracking and walking distance
- Considers opening hours and crowd patterns
- Includes efficient public transport connections
- Allows time for photos and brief stops
"""
            return result
        else:
            return f"""GENERAL ROUTE OPTIMIZATION:
Locations to optimize: {', '.join(location_names)}
Starting point: {start_point or 'First location'}

RECOMMENDATIONS:
1. Group nearby attractions together
2. Consider opening hours when planning sequence
3. Account for meal breaks every 3-4 hours
4. Allow extra time for popular tourist sites
5. Use public transport for distances >1km
6. Check for temporary closures or construction

For detailed routing, please specify the exact city and attractions."""

    except Exception as e:
        return f"Error optimizing route: {str(e)}"


@tool
def check_opening_hours(destination: str, travel_dates: str | None = None) -> str:
    """Check opening hours and seasonal schedules for major attractions.

    Args:
        destination: City or region name
        travel_dates: Travel date range to check for special schedules

    Returns:
        Opening hours information and timing recommendations
    """
    try:
        # Mock opening hours data
        # In production, would query APIs like Google Places, Foursquare, or attraction websites

        opening_hours_data = {
            "Rome": {
                "major_attractions": {
                    "Colosseum": {
                        "hours": "8:30 AM - 7:15 PM (summer), 8:30 AM - 4:30 PM (winter)",
                        "best_time": "Early morning (8:30-10 AM) or late afternoon (4-6 PM)",
                        "closed": "January 1, December 25",
                        "notes": "Last entry 1 hour before closing",
                    },
                    "Vatican Museums": {
                        "hours": "8:00 AM - 6:00 PM (Mon-Sat), closed Sundays except last Sunday of month",
                        "best_time": "Early morning or after 2 PM",
                        "closed": "Sundays (except last of month), religious holidays",
                        "notes": "Advance booking required, dress code enforced",
                    },
                    "Roman Forum": {
                        "hours": "8:30 AM - 7:15 PM (summer), 8:30 AM - 4:30 PM (winter)",
                        "best_time": "Morning before 10 AM",
                        "closed": "January 1, December 25",
                        "notes": "Combined ticket with Colosseum",
                    },
                    "Pantheon": {
                        "hours": "9:00 AM - 7:00 PM (Mon-Sat), 9:00 AM - 6:00 PM (Sunday)",
                        "best_time": "Late morning or early evening",
                        "closed": "January 1, May 1, December 25",
                        "notes": "Free entry, can be very crowded midday",
                    },
                },
                "restaurants": {
                    "general": "Most open 7:30-11 PM for dinner, closed 3-7 PM siesta",
                    "note": "Many close on Sundays or Mondays",
                },
                "museums": {
                    "general": "Most closed on Mondays, first Sunday of month free entry"
                },
            },
            "Paris": {
                "major_attractions": {
                    "Louvre Museum": {
                        "hours": "9:00 AM - 6:00 PM (Wed-Mon), 9:00 AM - 9:45 PM (Wed/Fri)",
                        "best_time": "Early morning or Wednesday/Friday evenings",
                        "closed": "Tuesdays, January 1, May 1, December 25",
                        "notes": "Advance booking recommended, free first Sunday of month (winter)",
                    },
                    "Eiffel Tower": {
                        "hours": "9:30 AM - 11:45 PM (summer), 9:30 AM - 6:30 PM (winter)",
                        "best_time": "Sunset for photos, early morning for shorter lines",
                        "closed": "Never (weather permitting)",
                        "notes": "Elevator reservations recommended",
                    },
                    "Notre-Dame": {
                        "hours": "Currently closed for restoration (until 2024)",
                        "best_time": "Exterior viewing anytime",
                        "closed": "Interior closed due to 2019 fire damage",
                        "notes": "Surrounding area and exterior viewable",
                    },
                    "Sacré-Cœur": {
                        "hours": "6:00 AM - 10:30 PM",
                        "best_time": "Early morning or sunset",
                        "closed": "Never",
                        "notes": "Dome access 8:30 AM - 8:00 PM, paid entry",
                    },
                },
                "restaurants": {
                    "general": "Lunch 12-2 PM, Dinner 7:30-10 PM",
                    "note": "Many close Sunday evenings and Mondays",
                },
            },
            "Tokyo": {
                "major_attractions": {
                    "Senso-ji Temple": {
                        "hours": "6:00 AM - 5:00 PM (temple), 6:00 AM - 7:00 PM (grounds)",
                        "best_time": "Early morning (6-8 AM) or evening",
                        "closed": "Never",
                        "notes": "Nakamise shopping street opens 10 AM",
                    },
                    "Tokyo Skytree": {
                        "hours": "8:00 AM - 10:00 PM",
                        "best_time": "Clear weather days, sunset views",
                        "closed": "Never (weather permitting)",
                        "notes": "Advance tickets recommended for observation decks",
                    },
                    "Tsukiji Outer Market": {
                        "hours": "5:00 AM - 2:00 PM (most stalls)",
                        "best_time": "Early morning 6-9 AM for freshest selection",
                        "closed": "Sundays and public holidays (many stalls)",
                        "notes": "Tuna auction moved to Toyosu, but food stalls remain",
                    },
                    "Imperial Palace East Gardens": {
                        "hours": "9:00 AM - 5:00 PM (Nov-Feb), 9:00 AM - 6:00 PM (Mar-Oct)",
                        "best_time": "Cherry blossom season (March-April), fall colors (November)",
                        "closed": "Mondays and Fridays",
                        "notes": "Free admission, bring passport",
                    },
                }
            },
        }

        city_key = None
        for city in opening_hours_data.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        if city_key:
            data: dict[str, Any] = cast(dict[str, Any], opening_hours_data[city_key])
            result = f"OPENING HOURS & TIMING FOR {city_key.upper()}:\n\n"

            result += "MAJOR ATTRACTIONS:\n"
            for attraction, info in data["major_attractions"].items():
                result += f"\n{attraction}:\n"
                result += f"  Hours: {info['hours']}\n"
                result += f"  Best time: {info['best_time']}\n"
                result += f"  Closed: {info['closed']}\n"
                result += f"  Notes: {info['notes']}\n"

            if "restaurants" in data:
                result += f"\nRESTAURANTS:\n{data['restaurants']['general']}\n"
                if data["restaurants"].get("note"):
                    result += f"Note: {data['restaurants']['note']}\n"

            if "museums" in data:
                result += f"\nMUSEUMS GENERAL INFO:\n{data['museums']['general']}\n"

            result += "\nTIMING RECOMMENDATIONS:\n"
            result += "• Book popular attractions in advance\n"
            result += "• Start early to avoid crowds\n"
            result += "• Allow extra time for security checks\n"
            result += "• Check for seasonal schedule changes\n"
            result += "• Verify hours on official websites before visiting\n"

            return result
        else:
            return f"""GENERAL OPENING HOURS GUIDANCE FOR {destination.upper()}:

TYPICAL PATTERNS:
• Museums: Usually 9/10 AM - 5/6 PM, often closed on Mondays
• Churches: Early morning - evening, may close during services
• Restaurants: Lunch 12-2/3 PM, Dinner 6/7-10/11 PM
• Shops: 9/10 AM - 6/7/8 PM, may close for lunch in smaller cities
• Tourist attractions: 9 AM - 5/6 PM, extended hours in summer

GENERAL TIPS:
• Many attractions close on major holidays
• First/last Sunday of month may have free entry to museums
• Religious sites may have restricted hours during services
• Seasonal variations common (longer summer hours)
• Advance booking recommended for popular sites

Please check official websites for current hours and temporary closures."""

    except Exception as e:
        return f"Error checking opening hours: {str(e)}"


@tool
def get_activity_recommendations(
    destination: str, travel_style: list[str], duration: int = 3
) -> str:
    """Get activity recommendations based on travel style and trip duration.

    Args:
        destination: City or region name
        travel_style: List of travel preferences (adventure, cultural, relaxed, etc.)
        duration: Trip duration in days

    Returns:
        Curated activity recommendations matching travel style
    """
    try:
        # Mock activity recommendations
        # In production, would use travel APIs, local tourism data, etc.

        activity_data = {
            "Rome": {
                "cultural": [
                    "Vatican Museums & Sistine Chapel guided tour",
                    "Underground Rome: Catacombs and archaeological sites",
                    "Roman Forum and Palatine Hill exploration",
                    "Capitoline Museums classical art collection",
                    "Santa Maria in Trastevere evening visit",
                    "Baths of Caracalla archaeological site",
                ],
                "adventure": [
                    "Via Appia Antica bike tour",
                    "Roman Castles day trip (Frascati, Castel Gandolfo)",
                    "Tivoli day trip: Villa d'Este and Hadrian's Villa",
                    "Rome by Vespa: hidden neighborhoods tour",
                    "Janiculum Hill sunset hike",
                    "Underground cave exploration (San Clemente)",
                ],
                "relaxed": [
                    "Villa Borghese park stroll and picnic",
                    "Trastevere neighborhood leisurely walk",
                    "Aperitivo crawl in Testaccio district",
                    "Thermal baths at QC Terme Roma",
                    "Sunset at Pincio Terrace",
                    "Local market tour (Campo de' Fiori)",
                ],
                "luxury": [
                    "Private Vatican after-hours tour",
                    "Michelin-starred restaurant experience",
                    "Private shopping tour in Via del Corso",
                    "Helicopter tour over Rome",
                    "Private chef cooking class in villa",
                    "Exclusive access to Palazzo Massimo",
                ],
                "family": [
                    "Gladiator training experience for kids",
                    "Interactive museum workshops",
                    "Rome's parks and playgrounds tour",
                    "Pizza making class for families",
                    "Time Travel Rome: AR historical tours",
                    "Villa Adriana gardens exploration",
                ],
            },
            "Paris": {
                "cultural": [
                    "Louvre Museum masterpieces tour",
                    "Musée d'Orsay Impressionist collection",
                    "Versailles Palace and gardens day trip",
                    "Opera Garnier guided tour",
                    "Sainte-Chapelle stained glass windows",
                    "Père Lachaise Cemetery famous graves tour",
                ],
                "adventure": [
                    "Seine River kayaking",
                    "Montmartre street art and graffiti tour",
                    "Paris Catacombs underground exploration",
                    "Hot air balloon over Château de Fontainebleau",
                    "Bike tour through Bois de Boulogne",
                    "Rock climbing at Fontainebleau",
                ],
                "relaxed": [
                    "Luxembourg Gardens leisurely stroll",
                    "Seine riverbank picnic",
                    "Marais district café hopping",
                    "Hammam Pacha spa experience",
                    "Canal Saint-Martin sunset walk",
                    "Book browsing at Shakespeare & Company",
                ],
                "luxury": [
                    "Private Champagne house tour in Reims",
                    "Michelin 3-star dining experience",
                    "Personal shopper on Champs-Élysées",
                    "Private Seine river cruise with dinner",
                    "Exclusive fashion atelier visit",
                    "Private palace guided tours",
                ],
            },
            "Tokyo": {
                "cultural": [
                    "Traditional tea ceremony experience",
                    "Kabuki theater performance",
                    "Senso-ji Temple morning prayers",
                    "Traditional craft workshops (pottery, calligraphy)",
                    "Imperial Palace East Gardens guided tour",
                    "Meiji Shrine ceremonial activities",
                ],
                "adventure": [
                    "Mt. Fuji day hike (seasonal)",
                    "Robot Restaurant dinner show",
                    "Shibuya crossing photography challenge",
                    "Harajuku fashion district exploration",
                    "Tokyo Bay water sports",
                    "Ninja training experience",
                ],
                "relaxed": [
                    "Traditional onsen hot springs",
                    "Zen meditation at Zojo-ji Temple",
                    "Cherry blossom viewing in parks",
                    "Traditional ryokan overnight stay",
                    "Japanese garden contemplation",
                    "Slow food tour in Yanaka district",
                ],
            },
            "Barcelona": {
                "cultural": [
                    "Gaudí architecture complete tour",
                    "Picasso Museum and artistic quarter",
                    "Flamenco show in authentic tablao",
                    "Gothic Quarter historical walking tour",
                    "Sagrada Família guided visit",
                    "Casa Batlló night visit",
                ],
                "adventure": [
                    "Costa Brava coastal hiking",
                    "Barcelona beach volleyball and surfing",
                    "Montjuïc cable car and castle exploration",
                    "Bike tour through Park Güell",
                    "Kayaking along Barceloneta beach",
                    "Rock climbing in Montserrat",
                ],
                "relaxed": [
                    "Park Güell sunset contemplation",
                    "Beach day at Barceloneta",
                    "Tapas crawl in El Born district",
                    "Thermal spas in nearby towns",
                    "Boquería Market food tasting",
                    "Café culture in Gràcia neighborhood",
                ],
            },
        }

        # Find matching city
        city_key = None
        for city in activity_data.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        if not city_key:
            return f"""GENERAL ACTIVITY RECOMMENDATIONS FOR {destination.upper()}:

Based on travel style {', '.join(travel_style)}, here are typical recommendations:

CULTURAL TRAVELERS:
• Visit main museums and historical sites
• Attend local cultural performances
• Take guided heritage tours
• Explore religious and architectural landmarks

ADVENTURE SEEKERS:
• Try local adventure sports
• Take active tours (biking, hiking)
• Explore off-the-beaten-path locations
• Participate in unique local experiences

RELAXED TRAVELERS:
• Enjoy local parks and gardens
• Experience spa and wellness activities
• Take leisurely neighborhood walks
• Sample local food and café culture

Please specify the exact city for detailed recommendations."""

        data = activity_data[city_key]
        result = f"ACTIVITY RECOMMENDATIONS FOR {city_key.upper()}\n"
        result += f"Trip duration: {duration} days\n\n"

        # Match travel styles to available categories
        style_matches = []
        for style in travel_style:
            style_lower = style.lower()
            for category in data.keys():
                if style_lower in category or category in style_lower:
                    style_matches.append(category)

        # If no exact matches, include cultural as default
        if not style_matches:
            style_matches = ["cultural"]

        # Remove duplicates
        style_matches = list(set(style_matches))

        for style_category in style_matches:
            if style_category in data:
                activities = data[style_category]
                result += f"{style_category.upper()} ACTIVITIES:\n"

                # Limit activities based on trip duration
                max_activities = min(len(activities), duration * 2)
                for _i, activity in enumerate(activities[:max_activities]):
                    result += f"• {activity}\n"
                result += "\n"

        result += f"SCHEDULING TIPS FOR {duration}-DAY TRIP:\n"
        if duration <= 2:
            result += "• Focus on 2-3 main activities per day\n"
            result += "• Choose attractions in same neighborhoods\n"
            result += "• Book skip-the-line tickets in advance\n"
        elif duration <= 4:
            result += "• Mix must-see attractions with neighborhood exploration\n"
            result += "• Include one relaxing activity per day\n"
            result += "• Consider day trips to nearby areas\n"
        else:
            result += "• Dedicate full days to different districts\n"
            result += "• Include slower-paced cultural immersion\n"
            result += "• Plan multiple day trips or regional exploration\n"

        result += "• Allow buffer time for spontaneous discoveries\n"
        result += "• Check seasonal availability and weather requirements\n"

        return result

    except Exception as e:
        return f"Error getting activity recommendations: {str(e)}"


@tool
def check_seasonal_considerations(destination: str, travel_month: str) -> str:
    """Check seasonal weather, events, and considerations for travel planning.

    Args:
        destination: City or region name
        travel_month: Month of travel (e.g., "January", "July")

    Returns:
        Seasonal travel information and recommendations
    """
    try:
        # Mock seasonal data
        # In production, would use weather APIs and event databases

        seasonal_data = {
            "Rome": {
                "January": {
                    "weather": "Cool and mild, 8-15°C (46-59°F), occasional rain",
                    "crowds": "Low tourist season, shorter lines",
                    "clothing": "Warm layers, waterproof jacket, comfortable walking shoes",
                    "pros": [
                        "Fewer crowds",
                        "Lower hotel prices",
                        "Cozy indoor attractions",
                    ],
                    "cons": [
                        "Shorter daylight hours",
                        "Some outdoor dining closed",
                        "Unpredictable weather",
                    ],
                    "events": ["Epiphany celebrations", "Winter sales shopping"],
                    "tips": [
                        "Book indoor activities",
                        "Museum hopping ideal",
                        "Pack umbrella",
                    ],
                },
                "April": {
                    "weather": "Pleasant spring, 15-20°C (59-68°F), mild rain possible",
                    "crowds": "Moderate, Easter crowds possible",
                    "clothing": "Light layers, light jacket for evenings",
                    "pros": [
                        "Perfect walking weather",
                        "Spring blooms",
                        "Easter celebrations",
                    ],
                    "cons": ["Variable weather", "Easter holiday crowds"],
                    "events": [
                        "Easter celebrations",
                        "Rome Marathon",
                        "Spring festivals",
                    ],
                    "tips": [
                        "Book Easter events early",
                        "Perfect for walking tours",
                        "Gardens in bloom",
                    ],
                },
                "July": {
                    "weather": "Hot and sunny, 25-32°C (77-90°F), occasional thunderstorms",
                    "crowds": "Peak tourist season, very crowded",
                    "clothing": "Light, breathable fabrics, sun protection, comfortable shoes",
                    "pros": [
                        "Long daylight hours",
                        "Outdoor dining",
                        "Summer festivals",
                    ],
                    "cons": ["Very hot midday", "Crowded attractions", "Higher prices"],
                    "events": [
                        "Summer festivals",
                        "Outdoor concerts",
                        "Long museum hours",
                    ],
                    "tips": [
                        "Start early, siesta midday",
                        "Book everything in advance",
                        "Stay hydrated",
                    ],
                },
            },
            "Paris": {
                "January": {
                    "weather": "Cold and wet, 3-7°C (37-45°F), frequent rain",
                    "crowds": "Low season, peaceful museums",
                    "clothing": "Heavy coat, scarf, waterproof boots",
                    "pros": ["Museum season", "Winter sales", "Cozy cafés"],
                    "cons": [
                        "Limited daylight",
                        "Cold weather",
                        "Some outdoor attractions closed",
                    ],
                    "events": ["Winter sales", "Fashion Week"],
                    "tips": ["Focus on museums", "Enjoy warm cafés", "Layer clothing"],
                },
                "May": {
                    "weather": "Mild and pleasant, 15-20°C (59-68°F), occasional showers",
                    "crowds": "Moderate, pleasant touring conditions",
                    "clothing": "Light layers, light rain jacket",
                    "pros": [
                        "Perfect weather",
                        "Spring blooms",
                        "Outdoor café season starts",
                    ],
                    "cons": ["Spring rain showers", "Moderate crowds"],
                    "events": ["Labor Day", "Museums Night", "Spring festivals"],
                    "tips": [
                        "Best walking weather",
                        "Gardens beautiful",
                        "Pack light rain gear",
                    ],
                },
                "August": {
                    "weather": "Warm, 20-25°C (68-77°F), generally pleasant",
                    "crowds": "Many locals on vacation, mixed tourist levels",
                    "clothing": "Summer clothes, light layers for evening",
                    "pros": ["Warm weather", "Long days", "Summer events"],
                    "cons": [
                        "Many restaurants closed",
                        "Locals away",
                        "Some services reduced",
                    ],
                    "events": ["Paris Plages", "Outdoor festivals", "Summer concerts"],
                    "tips": [
                        "Check restaurant closures",
                        "Enjoy outdoor spaces",
                        "Book ahead",
                    ],
                },
            },
        }

        city_key = None
        for city in seasonal_data.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        month_key = None
        for month in [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ]:
            if month.lower() in travel_month.lower():
                month_key = month
                break

        if city_key and month_key:
            if month_key in seasonal_data[city_key]:
                data = seasonal_data[city_key][month_key]
                result = (
                    f"SEASONAL GUIDE: {city_key.upper()} in {month_key.upper()}\n\n"
                )

                result += f"WEATHER: {data['weather']}\n"
                result += f"CROWD LEVELS: {data['crowds']}\n"
                result += f"CLOTHING: {data['clothing']}\n\n"

                result += "PROS:\n"
                for pro in data["pros"]:
                    result += f"• {pro}\n"

                result += "\nCONS:\n"
                for con in data["cons"]:
                    result += f"• {con}\n"

                result += f"\nEVENTS: {', '.join(data['events'])}\n\n"

                result += "TIPS:\n"
                for tip in data["tips"]:
                    result += f"• {tip}\n"

                return result

        # Fallback for unknown combinations
        return f"""GENERAL SEASONAL GUIDANCE: {destination.upper()} in {travel_month.upper()}

RESEARCH RECOMMENDATIONS:
• Check local weather patterns and averages
• Research peak tourist seasons and pricing
• Look for seasonal events and festivals
• Consider daylight hours and seasonal closures
• Check local clothing and cultural considerations
• Review seasonal transportation schedules
• Verify attraction hours and seasonal availability

GENERAL SEASONAL PATTERNS:
• Summer: Warmer weather, longer days, more crowds, higher prices
• Winter: Cooler weather, shorter days, fewer crowds, lower prices
• Spring/Fall: Moderate weather and crowds, good value seasons
• Holiday periods: Increased crowds and prices regardless of season

For specific information, consult local tourism websites and weather services."""

    except Exception as e:
        return f"Error checking seasonal considerations: {str(e)}"
