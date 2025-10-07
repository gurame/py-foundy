"""Story-specific tools for photo opportunities, memory creation, and travel narratives."""

from __future__ import annotations

from typing import Any, cast

from langchain_core.tools import tool


@tool
def get_photo_opportunities(
    destination: str, travel_style: list[str], season: str | None = None
) -> str:
    """Get photo opportunity recommendations based on destination and travel style.

    Args:
        destination: City or region name
        travel_style: List of travel preferences
        season: Season or month of travel

    Returns:
        Curated photo opportunity suggestions with timing and technique tips
    """
    try:
        # Mock photo opportunity data
        # In production, would integrate with photography communities, Instagram APIs, etc.

        photo_data = {
            "Rome": {
                "golden_hour": [
                    "Trevi Fountain at sunrise (6:30-7:30 AM) - Empty fountains, golden light",
                    "St. Peter's Dome from Janiculum Hill at sunset - Classic silhouette shot",
                    "Roman Forum sunrise from Capitoline Hill - Dramatic ruins backlit",
                    "Pantheon interior at golden hour - Light beam through oculus",
                    "Trastevere cobblestone streets during magic hour - Warm stone textures",
                ],
                "architectural": [
                    "Spiral staircase at Vatican Museums - Leading lines photography",
                    "Colosseum arches from inside looking out - Frame within frame",
                    "Castel Sant'Angelo reflection in Tiber River - Symmetry shot",
                    "Spanish Steps geometric patterns from top - Abstract architecture",
                    "Baths of Caracalla ruins silhouette - Dramatic ancient remains",
                ],
                "cultural": [
                    "Street musicians in Trastevere squares - Candid performance shots",
                    "Local nonna making pasta in traditional restaurant - Food preparation",
                    "Market vendors at Campo de' Fiori - Colorful produce displays",
                    "Pilgrims at St. Peter's Square - Human scale against vastness",
                    "Artisans working in small workshops - Traditional craftsmanship",
                ],
                "food": [
                    "Gelato preparation process - Behind-the-scenes food art",
                    "Pizza being tossed in traditional pizzeria - Action food photography",
                    "Colorful aperitivo spread at sunset - Lifestyle food styling",
                    "Fresh pasta hanging in shop windows - Textures and patterns",
                    "Wine barrels in ancient cellars - Atmospheric low-light shots",
                ],
            },
            "Paris": {
                "golden_hour": [
                    "Eiffel Tower from Trocadéro at sunrise - Classic Paris postcard",
                    "Seine River reflections at sunset - Mirror-like water surfaces",
                    "Montmartre windmills during golden hour - Rustic Paris charm",
                    "Louvre Pyramid at blue hour - Modern meets classical",
                    "Latin Quarter narrow streets in morning light - Atmospheric alleys",
                ],
                "architectural": [
                    "Arc de Triomphe from underneath - Dramatic perspective looking up",
                    "Notre-Dame flying buttresses - Gothic architectural details",
                    "Sacré-Cœur steps panorama - Leading lines with city backdrop",
                    "Palace of Versailles hall of mirrors - Infinite reflections",
                    "Modern La Défense district - Glass and steel abstractions",
                ],
                "cultural": [
                    "Artists painting at Place du Tertre - Creative process in action",
                    "Café terraces with people watching - Quintessential Parisian lifestyle",
                    "Book sellers along the Seine - Literary culture preservation",
                    "Fashion displays in Marais boutiques - Style and elegance",
                    "Street performers in the Metro - Underground cultural life",
                ],
                "food": [
                    "Macarons being made at Ladurée - Precision pastry artistry",
                    "Cheese aging in fromagerie caves - Traditional food craftsmanship",
                    "Fresh croissants in bakery ovens - Morning ritual documentation",
                    "Wine tasting in candlelit cellars - Atmospheric gastronomy",
                    "Market stalls at Marché des Enfants Rouges - Colorful food diversity",
                ],
            },
            "Tokyo": {
                "golden_hour": [
                    "Tokyo Skytree at sunrise from Sumida River - Urban landscape reflection",
                    "Mount Fuji view from Tokyo during clear sunrise - Epic city-nature contrast",
                    "Shibuya crossing from above at sunset - Human traffic patterns",
                    "Imperial Palace gardens at golden hour - Traditional tranquility",
                    "Tsukiji Market at dawn - Early morning energy and mist",
                ],
                "architectural": [
                    "Senso-ji Temple gate dramatic angles - Traditional Japanese design",
                    "Modern Tokyo station glass ceiling - Contemporary architecture",
                    "Bamboo forest paths in temple grounds - Natural architectural elements",
                    "Traditional ryokan interiors - Minimalist Japanese aesthetics",
                    "Neon signs reflection in rain puddles - Urban night photography",
                ],
                "cultural": [
                    "Tea ceremony preparation ritual - Traditional cultural practices",
                    "Sumo training early morning - Athletic culture documentation",
                    "Salary workers during rush hour - Modern Japanese lifestyle",
                    "Elderly practicing tai chi in parks - Intergenerational activities",
                    "Cosplay culture in Harajuku - Contemporary youth expression",
                ],
                "food": [
                    "Sushi chef knife skills close-up - Precision culinary artistry",
                    "Ramen preparation steam and fire - Dynamic kitchen action",
                    "Wagyu marbling patterns - Food as art macro photography",
                    "Bento box arrangement process - Aesthetic food presentation",
                    "Street food preparation at festivals - Cultural food traditions",
                ],
            },
            "Barcelona": {
                "golden_hour": [
                    "Sagrada Família facades at sunrise - Gaudí's vision in golden light",
                    "Park Güell mosaic benches at sunset - Colorful artistic details",
                    "Gothic Quarter shadows and light - Medieval atmosphere",
                    "Barcelona beachfront at golden hour - Urban coast lifestyle",
                    "Montjuïc castle sunset panorama - City overview photography",
                ],
                "architectural": [
                    "Casa Batlló curved windows - Gaudí's organic architectural vision",
                    "Gothic Cathedral flying buttresses - Medieval stone mastery",
                    "Casa Milà (La Pedrera) rooftop - Surreal architectural sculptures",
                    "Palau de la Música Catalana interior - Modernist decorative arts",
                    "Contemporary architecture in Poblenou - Modern Barcelona evolution",
                ],
                "cultural": [
                    "Flamenco dancers passionate expressions - Emotional performance art",
                    "FC Barcelona fans celebrating - Sports culture intensity",
                    "Artists in Gràcia neighborhood studios - Creative community life",
                    "Traditional human towers (castells) - Unique Catalan tradition",
                    "Street art in El Raval district - Urban contemporary culture",
                ],
                "food": [
                    "Paella preparation over open fire - Traditional cooking methods",
                    "Tapas variety at crowded bars - Social dining culture",
                    "Jamón ibérico slicing technique - Artisanal food preparation",
                    "Pintxos colorful presentations - Aesthetic small plate dining",
                    "Market stalls at La Boquería - Vibrant food market atmosphere",
                ],
            },
        }

        # Find matching city
        city_key = None
        for city in photo_data.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        if not city_key:
            return f"""GENERAL PHOTO OPPORTUNITIES FOR {destination.upper()}:

UNIVERSAL PHOTOGRAPHY TECHNIQUES:
• Golden Hour Magic: Shoot 1 hour after sunrise and 1 hour before sunset
• Blue Hour Drama: 20-30 minutes after sunset for city lights with sky color
• Leading Lines: Use streets, bridges, stairs to guide viewer's eye
• Frame Within Frame: Use doorways, windows, arches to frame subjects
• Rule of Thirds: Place key elements along imaginary grid lines
• Reflections: Seek water, glass, mirrors for doubled compositions
• Human Scale: Include people to show size and add life to scenes

TRAVEL PHOTOGRAPHY ESSENTIALS:
• Research sunset/sunrise times and directions
• Scout locations during different times of day
• Capture both wide establishing shots and intimate details
• Document local people and daily life with respect
• Include food, signs, architecture that tells the place's story
• Take photos of experiences, not just landmarks

STORYTELLING THROUGH PHOTOS:
• Beginning: Travel preparation and departure
• Middle: Journey experiences, challenges, discoveries
• End: Reflections, souvenirs, returning home changed"""

        data = photo_data[city_key]
        result = f"PHOTO OPPORTUNITIES: {city_key.upper()}\n"
        if season:
            result += f"Season: {season}\n\n"
        else:
            result += "\n"

        # Match travel style to photo categories
        style_matches = []
        for style in travel_style:
            style_lower = style.lower()
            if "cultural" in style_lower or "culture" in style_lower:
                style_matches.append("cultural")
            elif "food" in style_lower or "gastronomy" in style_lower:
                style_matches.append("food")
            elif "architecture" in style_lower or "history" in style_lower:
                style_matches.append("architectural")

        # Always include golden hour opportunities
        if "golden_hour" not in style_matches:
            style_matches.insert(0, "golden_hour")

        # If no specific matches, include cultural
        if len(style_matches) == 1:  # Only golden_hour
            style_matches.append("cultural")

        for category in style_matches:
            if category in data:
                result += f"{category.upper().replace('_', ' ')} PHOTOGRAPHY:\n"
                for opportunity in data[category][:4]:  # Limit to top 4 per category
                    result += f"• {opportunity}\n"
                result += "\n"

        # Add general photography tips
        result += "PHOTOGRAPHY TIPS:\n"
        result += "• Best light occurs during golden hour and blue hour\n"
        result += "• Arrive early to scout locations and avoid crowds\n"
        result += "• Respect local customs when photographing people\n"
        result += "• Bring extra batteries and memory cards\n"
        result += "• Consider tripod for low-light and architectural shots\n"
        result += "• Backup photos regularly to cloud storage\n"

        if season:
            seasonal_tips = {
                "January": "• Layer up for cold weather shooting\n• Shorter daylight hours require planning\n• Snow and frost create unique opportunities",
                "April": "• Spring flowers and blossoms add color\n• Variable weather requires weatherproofing\n• Longer days extend shooting opportunities",
                "July": "• Strong summer light requires early/late shooting\n• Heat may affect equipment performance\n• Long days provide extended golden hour",
                "October": "• Autumn colors enhance landscape photography\n• Comfortable temperatures for all-day shooting\n• Clearer skies often provide better visibility",
            }

            for month, tips in seasonal_tips.items():
                if month.lower() in season.lower():
                    result += f"\nSEASONAL TIPS FOR {month.upper()}:\n{tips}\n"
                    break

        return result

    except Exception as e:
        return f"Error getting photo opportunities: {str(e)}"


@tool
def create_memory_prompts(destination: str, duration: int, travelers: int = 1) -> str:
    """Create memory-making prompts and journaling suggestions for travel.

    Args:
        destination: City or region name
        duration: Trip length in days
        travelers: Number of travelers

    Returns:
        Memory-making prompts and documentation suggestions
    """
    try:
        # Create personalized memory prompts based on destination and trip details

        base_prompts = {
            "pre_travel": [
                "What am I most excited to discover about this destination?",
                "What preconceptions do I have that I hope will be challenged?",
                "What does this trip represent in my personal journey?",
                "How do I want to be different when I return home?",
                "What local custom or tradition am I most curious to experience?",
            ],
            "daily_reflection": [
                "What surprised me most today?",
                "Which local did I meet, and what did they teach me?",
                "What challenged my comfort zone today?",
                "How did this place smell, sound, and feel different from home?",
                "What moment made me pause and truly appreciate where I am?",
                "If I could capture one emotion from today, what would it be?",
            ],
            "cultural_immersion": [
                "How do locals interact differently here than at home?",
                "What values does this culture prioritize that mine doesn't?",
                "What would I adopt from this lifestyle if I could?",
                "How has my perspective on [topic] changed since being here?",
                "What stereotype about this place was completely wrong?",
            ],
            "post_travel": [
                "How am I different now than when I left?",
                "What insight from this trip will I carry forward?",
                "Which memory, if I could only keep one, would it be?",
                "What aspect of this culture do I want to integrate into my life?",
                "How has this journey changed my definition of [home/adventure/culture]?",
            ],
        }

        destination_specific = {
            "Rome": {
                "history_connection": [
                    "Standing in the Colosseum, what does 'empire' mean to me now?",
                    "How do these ancient ruins make me think about permanence and legacy?",
                    "What would I have been like as a Roman citizen 2000 years ago?",
                ],
                "food_culture": [
                    "How does the Italian approach to meals differ from mine?",
                    "What does this family-style dining teach me about relationships?",
                    "How has pasta-making changed my understanding of 'slow food'?",
                ],
            },
            "Paris": {
                "art_inspiration": [
                    "How do the colors and light in Impressionist paintings feel different here?",
                    "What does Parisian 'savoir-vivre' mean to me personally?",
                    "How has French café culture shifted my relationship with time?",
                ],
                "romance_city": [
                    "What makes Paris feel romantic beyond the clichés?",
                    "How do Parisians express style and elegance differently?",
                    "What would 'living like a Parisian' mean in my daily life?",
                ],
            },
            "Tokyo": {
                "tradition_modernity": [
                    "How do ancient temples coexist with neon-lit technology here?",
                    "What does Japanese 'omotenashi' (hospitality) teach about service?",
                    "How has the concept of 'wa' (harmony) influenced my day?",
                ],
                "mindfulness": [
                    "What did the tea ceremony teach me about presence?",
                    "How do Japanese aesthetics change my view of beauty?",
                    "What would 'ikigai' (life purpose) mean in my context?",
                ],
            },
            "Barcelona": {
                "creativity_expression": [
                    "How does Gaudí's architecture inspire my own creativity?",
                    "What does Catalonian independence spirit teach about identity?",
                    "How has the Spanish concept of 'siesta' challenged my productivity beliefs?",
                ],
                "community_celebration": [
                    "What does Barcelona's street festival culture teach about community?",
                    "How do Catalans balance work and celebration differently than I do?",
                    "What would bringing more 'fiesta' into my life look like?",
                ],
            },
        }

        # Find matching destination
        city_key = None
        for city in destination_specific.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        result = f"MEMORY-MAKING PROMPTS: {destination.upper()}\n"
        result += f"Trip Duration: {duration} days | Travelers: {travelers}\n\n"

        # Pre-travel preparation
        result += "BEFORE YOU GO:\n"
        for prompt in base_prompts["pre_travel"][:3]:
            result += f"• {prompt}\n"
        result += "\n"

        # Daily reflection prompts
        result += "DAILY REFLECTION QUESTIONS:\n"
        for i, prompt in enumerate(base_prompts["daily_reflection"][:4]):
            result += f"Day {i+1}: {prompt}\n"
        result += "\n"

        # Destination-specific prompts
        if city_key:
            dest_data = destination_specific[city_key]
            result += f"{city_key.upper()}-SPECIFIC REFLECTIONS:\n"
            for category, prompts in dest_data.items():
                category_name = category.replace("_", " ").title()
                result += f"\n{category_name}:\n"
                for prompt in prompts[:2]:
                    result += f"• {prompt}\n"

        # Cultural immersion prompts
        result += "\nCULTURAL UNDERSTANDING:\n"
        for prompt in base_prompts["cultural_immersion"][:3]:
            result += f"• {prompt}\n"

        # Memory capture suggestions
        result += "\nMEMORY CAPTURE IDEAS:\n"
        result += "• Daily voice notes: Record 2-minute reflections each evening\n"
        result += (
            "• Photo essays: Create themed collections (doors, food, people, details)\n"
        )
        result += "• Collect ephemera: Tickets, receipts, maps, business cards\n"
        result += (
            "• Local interaction log: Names, professions, advice from locals met\n"
        )
        result += "• Sensory journal: What did each day smell, sound, taste like?\n"
        result += (
            "• Challenge documentation: When did you feel uncomfortable and why?\n"
        )
        result += "• Learning log: New words, customs, skills acquired daily\n"

        # Group travel specific prompts
        if travelers > 1:
            result += "\nGROUP TRAVEL REFLECTIONS:\n"
            result += "• How did traveling together change our relationships?\n"
            result += (
                "• What did each person contribute that enhanced the experience?\n"
            )
            result += "• Which moments of disagreement led to growth?\n"
            result += "• How do we each see this destination differently?\n"

        # Duration-specific guidance
        if duration <= 3:
            result += "\nSHORT TRIP FOCUS:\n"
            result += "• Concentrate on one deep cultural experience daily\n"
            result += "• Quality over quantity - fewer places, deeper engagement\n"
            result += "• Capture the essence rather than comprehensive coverage\n"
        elif duration <= 7:
            result += "\nMEDIUM TRIP PACING:\n"
            result += "• Allow time for both planned and spontaneous experiences\n"
            result += "• Include one 'nothing' day for reflection and integration\n"
            result += "• Document how your perspective evolves throughout\n"
        else:
            result += "\nEXTENDED TRAVEL DEPTH:\n"
            result += (
                "• Notice how familiarity changes your relationship with the place\n"
            )
            result += "• Track personal growth and habit changes over time\n"
            result += "• Document the journey from tourist to temporary local\n"

        # Post-travel integration
        result += "\nAFTER RETURNING HOME:\n"
        for prompt in base_prompts["post_travel"][:3]:
            result += f"• {prompt}\n"

        result += "\nINTEGRATION PRACTICES:\n"
        result += "• Create a photo book or scrapbook within one month\n"
        result += "• Write thank-you notes to locals who made an impact\n"
        result += "• Identify three specific changes to implement in daily life\n"
        result += "• Plan how to maintain connections made during travel\n"
        result += (
            "• Share stories that focus on personal transformation, not just sights\n"
        )

        return result

    except Exception as e:
        return f"Error creating memory prompts: {str(e)}"


@tool
def generate_cultural_stories(destination: str, interests: list[str]) -> str:
    """Generate cultural stories and historical narratives for travel context.

    Args:
        destination: City or region name
        interests: List of traveler interests and preferences

    Returns:
        Cultural stories and historical narratives to enrich travel experience
    """
    try:
        # Mock cultural story database
        # In production, would integrate with historical databases, local storytelling resources

        cultural_narratives = {
            "Rome": {
                "founding_myth": {
                    "title": "The Tale of Romulus and Remus",
                    "story": "Legend tells of twin brothers abandoned on the Tiber's banks, nursed by a she-wolf, who grew to found the eternal city. When you walk the seven hills, you're following the footsteps of this mythic beginning where civilization rose from wild origins.",
                    "connection": "Consider how every great city starts with a story. What founding myth would your hometown have?",
                    "locations": ["Capitoline Hill", "Palatine Hill", "Tiber Island"],
                },
                "gladiator_legacy": {
                    "title": "The Human Drama of the Arena",
                    "story": "The Colosseum wasn't just about violence—it was Rome's social equalizer where emperors sat with slaves, where careers were made and ended, where exotic animals from across the empire met Roman citizens who'd never left the city.",
                    "connection": "Think about modern spectacles and entertainment. What do our venues say about our values?",
                    "locations": ["Colosseum", "Ludus Magnus", "Baths of Caracalla"],
                },
                "underground_christian": {
                    "title": "The Secret Faith Underground",
                    "story": "Beneath Rome's streets lie miles of catacombs where early Christians practiced their forbidden faith, creating the world's first religious underground movement. Their courage to maintain beliefs under persecution shaped Western civilization.",
                    "connection": "What beliefs do you hold that require courage to maintain?",
                    "locations": [
                        "Catacombs of San Callisto",
                        "San Clemente Basilica",
                        "Santa Maria in Trastevere",
                    ],
                },
                "renaissance_patronage": {
                    "title": "When Popes Commissioned Genius",
                    "story": "The Vatican's art wasn't just decoration—it was propaganda, theology, and human ambition carved in marble. Michelangelo painted the Sistine Chapel reluctantly, Bernini competed with Borromini, and every statue tells a story of power, faith, and artistic genius.",
                    "connection": "How do we support artists and creativity in our time?",
                    "locations": [
                        "Sistine Chapel",
                        "St. Peter's Basilica",
                        "Palazzo Altemps",
                    ],
                },
            },
            "Paris": {
                "revolutionary_spirit": {
                    "title": "The Streets That Changed the World",
                    "story": "The narrow streets of Paris witnessed revolution that echoed across centuries. From the storming of the Bastille to the barricades of Les Misérables, these cobblestones absorbed the blood and dreams of people demanding liberty, equality, fraternity.",
                    "connection": "What would you be willing to revolutionize in your own life?",
                    "locations": [
                        "Place de la Bastille",
                        "Panthéon",
                        "Père Lachaise Cemetery",
                    ],
                },
                "artistic_bohemian": {
                    "title": "The Starving Artists of Montmartre",
                    "story": "In tiny studios on Montmartre's slopes, Picasso, Renoir, and Toulouse-Lautrec created movements that changed how humanity sees beauty. They lived on wine and bread, painted by candlelight, and transformed poverty into artistic revolution.",
                    "connection": "What would you sacrifice to pursue your creative passion?",
                    "locations": [
                        "Montmartre",
                        "Musée de l'Orangerie",
                        "Place du Tertre",
                    ],
                },
                "cafe_philosophy": {
                    "title": "Where Ideas Were Born Over Coffee",
                    "story": "Parisian cafés weren't just places to drink—they were laboratories of thought. Sartre and de Beauvoir debated existentialism at Café de Flore, American writers found inspiration at Shakespeare & Company, revolutionaries planned futures over espresso.",
                    "connection": "Where do your best ideas come from? What environment sparks your thinking?",
                    "locations": [
                        "Café de Flore",
                        "Les Deux Magots",
                        "Shakespeare & Company",
                    ],
                },
                "underground_resistance": {
                    "title": "The Paris Metro's Secret War",
                    "story": "During WWII, the Paris Metro became a hidden network of resistance. Secret messages traveled on train walls, safe houses hid in abandoned stations, and ordinary citizens became heroes by simply maintaining humanity in inhumane times.",
                    "connection": "How do we maintain our values when the world around us seems to have lost its way?",
                    "locations": [
                        "Métro stations",
                        "Memorial de la Shoah",
                        "Musée de la Résistance",
                    ],
                },
            },
            "Tokyo": {
                "phoenix_rising": {
                    "title": "From Ashes to Neon: Tokyo's Resilience",
                    "story": "Tokyo has been destroyed and rebuilt multiple times—by earthquakes, fires, war, and tsunamis. Each time, it rose different but stronger. The city you see today represents layers of recovery, adaptation, and the Japanese spirit of 'gaman' (enduring the seemingly unbearable).",
                    "connection": "How do you rebuild after life's disasters? What makes you resilient?",
                    "locations": [
                        "Imperial Palace East Gardens",
                        "Tokyo Station",
                        "Senso-ji Temple",
                    ],
                },
                "samurai_salaryman": {
                    "title": "The Evolution of Japanese Honor",
                    "story": "Today's Tokyo salarymen carry the disciplined spirit of ancient samurai—loyalty to the group, dedication to craft, honor in service. The morning rush hour is a modern ritual of commitment, the lifetime employment system a new form of feudal loyalty.",
                    "connection": "What codes of honor guide your daily life? How do ancient values translate to modern work?",
                    "locations": ["Shibuya crossing", "Tokyo Station", "Meiji Shrine"],
                },
                "floating_world": {
                    "title": "The Art of Fleeting Beauty",
                    "story": "'Ukiyo' or the floating world philosophy influenced everything from geisha culture to manga. The Japanese understanding that beauty is most precious because it's temporary—cherry blossoms, seasonal food, the perfect moment—shapes how Tokyo lives.",
                    "connection": "How do you appreciate temporary beauty in your life? What moments do you treasure because they don't last?",
                    "locations": [
                        "Yoshiwara district",
                        "Ueno Park",
                        "traditional ryokan",
                    ],
                },
            },
            "Barcelona": {
                "gaudi_vision": {
                    "title": "The Architect Who Saw Nature's Mathematics",
                    "story": "Antoni Gaudí didn't just design buildings—he discovered God's geometry in nature and translated it into stone. Every curve of Sagrada Família mirrors tree branches, every mosaic reflects Mediterranean light. He spent his final years as a religious hermit, devoted to creating heaven on earth.",
                    "connection": "Where do you find divine inspiration in everyday nature? How do you translate your deepest beliefs into your work?",
                    "locations": ["Sagrada Família", "Park Güell", "Casa Batlló"],
                },
                "catalan_identity": {
                    "title": "The Language That Refused to Die",
                    "story": "For decades, Franco's dictatorship tried to erase Catalonian culture—banning the language, outlawing traditions, suppressing identity. Yet in secret, grandmothers taught Catalan to grandchildren, underground schools preserved literature, and culture survived through quiet resistance.",
                    "connection": "What parts of your heritage are you responsible for preserving? How do you maintain identity under pressure?",
                    "locations": [
                        "Gothic Quarter",
                        "Palau de la Música Catalana",
                        "Gràcia neighborhood",
                    ],
                },
                "civil_war_memory": {
                    "title": "The City That Chose Its Future",
                    "story": "Barcelona was the last major city to fall to Franco's forces, holding out as a beacon of republican hopes. The scars of civil war are still visible—in bullet holes on building walls, in the stories elders tell, in the fierce independence that shapes modern Catalonia.",
                    "connection": "What causes would you fight for? How do communities heal from deep divisions?",
                    "locations": [
                        "Montjuïc Castle",
                        "El Born Cultural Center",
                        "Memorial sites",
                    ],
                },
            },
        }

        # Find matching destination
        city_key = None
        for city in cultural_narratives.keys():
            if city.lower() in destination.lower():
                city_key = city
                break

        if not city_key:
            return f"""GENERAL CULTURAL STORIES FOR {destination.upper()}:

UNIVERSAL THEMES TO EXPLORE:
• Foundation Stories: Every place has origin myths and founding legends
• Resilience Narratives: How did this place survive disasters and challenges?
• Cultural Exchange: What outside influences shaped local traditions?
• Underground Movements: What hidden histories exist beneath the surface?
• Artistic Innovation: Who were the creative rebels that changed perspectives?
• Daily Life Evolution: How has ordinary life changed over generations?

STORY DISCOVERY TECHNIQUES:
• Talk to elderly locals about "how things used to be"
• Visit local history museums for personal artifacts and stories
• Look for historical plaques and markers throughout the city
• Explore neighborhoods beyond tourist areas for authentic culture
• Ask guides about family stories and local legends
• Research what happened here during major historical events

CONNECTION PROMPTS:
• How do local struggles mirror challenges in your own life?
• What values from this culture would benefit your community?
• How do historical events here relate to current global issues?
• What can ancient wisdom teach about modern problems?"""

        data = cultural_narratives[city_key]
        result = f"CULTURAL STORIES: {city_key.upper()}\n\n"

        # Match interests to available story themes
        interest_matches = []
        for interest in interests:
            interest_lower = interest.lower()
            if "history" in interest_lower or "cultural" in interest_lower:
                # Include historical stories
                for story_key in data.keys():
                    if story_key not in interest_matches:
                        interest_matches.append(story_key)
            elif "art" in interest_lower or "architecture" in interest_lower:
                # Look for art-related stories
                art_stories = [
                    k
                    for k in data.keys()
                    if "art" in k
                    or "architect" in k
                    or "gaudi" in k
                    or "renaissance" in k
                ]
                interest_matches.extend(art_stories)
            elif "adventure" in interest_lower:
                # Look for dramatic/action stories
                adventure_stories = [
                    k
                    for k in data.keys()
                    if "war" in k or "revolution" in k or "underground" in k
                ]
                interest_matches.extend(adventure_stories)

        # If no specific matches, include 2-3 representative stories
        if not interest_matches:
            interest_matches = list(data.keys())[:3]
        else:
            # Remove duplicates and limit
            interest_matches = list(set(interest_matches))[:3]

        for story_key in interest_matches:
            if story_key in data:
                story = cast(dict[str, Any], data[story_key])
                title = cast(str, story["title"])
                story_text = cast(str, story["story"])
                connection = cast(str, story["connection"])
                locations = cast(list[str], story["locations"])

                result += f"{title.upper()}\n"
                result += f"{story_text}\n\n"
                result += f"PERSONAL CONNECTION: {connection}\n\n"
                result += f"RELATED LOCATIONS: {', '.join(locations)}\n"
                result += "─" * 50 + "\n\n"

        # Add general storytelling guidance
        result += "STORYTELLING ENGAGEMENT TIPS:\n"
        result += "• Ask locals about family stories connected to historical sites\n"
        result += "• Look for details that reveal human stories (worn steps, scratches, repairs)\n"
        result += "• Imagine daily life during different historical periods\n"
        result += "• Connect historical events to personal experiences and values\n"
        result += (
            "• Document how these stories change your understanding of the place\n"
        )
        result += "• Share stories that emphasize human connections across time and culture\n\n"

        result += "STORY DISCOVERY QUESTIONS:\n"
        result += "• What happened on this exact spot 100, 500, 1000 years ago?\n"
        result += "• Whose daily routines once included walking these same streets?\n"
        result += "• What dreams and fears motivated people who lived here before me?\n"
        result += (
            "• How would historical figures react to the changes they'd see today?\n"
        )
        result += "• What stories are hidden in the architecture, street names, local customs?\n"

        return result

    except Exception as e:
        return f"Error generating cultural stories: {str(e)}"
