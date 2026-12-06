"""Topic Discovery & Viral Selection Engine (100% Free, Zero API Keys).

Generates Top 10 Viral General Topics and Top 10 Trending Kids Topics,
scores each on viral hook, retention, 3D visual potential, and RPM fit,
and selects the #1 best topic from each category for daily 62s reel production.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class TopicCandidate:
    id: str
    category: str  # "general" or "kids"
    sub_niche: str
    title: str
    hook: str
    angle: str
    hook_score: int
    curiosity_score: int
    visual_3d_score: int
    retention_score: int
    rpm_score: int
    total_score: float
    hashtags: list[str]
    tags: list[str]


GENERAL_TOPIC_BANK: list[dict] = [
    {
        "id": "gen_kailasa_temple",
        "sub_niche": "Sanatan Temples & Ancient Tech",
        "title": "Kailasa Temple: Carved Top-Down From One Single Mountain",
        "hook": "Engineers say carving this temple today would be almost impossible.",
        "angle": "Monolithic top-down excavation of Ellora's Kailasa Temple removing 400,000 tons of basalt rock with zero mortar.",
        "hook_score": 98,
        "curiosity_score": 97,
        "visual_3d_score": 99,
        "retention_score": 96,
        "rpm_score": 92,
        "hashtags": [
            "#KailasaTemple", "#AncientTechnology", "#SanatanDharma", "#ElloraCaves",
            "#IndianArchitecture", "#MysteryHistory", "#EngineeringMarvel", "#Shorts",
            "#YouTubeShorts", "#ViralFacts", "#AncientIndia", "#HistoryShorts"
        ],
        "tags": [
            "Kailasa Temple", "Ellora Caves", "Ancient Indian Technology", "Sanatan Temple",
            "Monolithic Architecture", "Top Down Carving", "Ancient Engineering", "Mystery Shorts"
        ],
    },
    {
        "id": "gen_konark_sundial",
        "sub_niche": "Sanatan Temples & Ancient Tech",
        "title": "Konark Sun Temple: A 750-Year-Old Stone Clock Accurate to the Minute",
        "hook": "This ancient stone wheel tells exact time without electricity or gears.",
        "angle": "How the 24 carved wheels of Konark Sun Temple act as precision sundials using shadow geometry.",
        "hook_score": 95,
        "curiosity_score": 94,
        "visual_3d_score": 96,
        "retention_score": 93,
        "rpm_score": 90,
        "hashtags": ["#KonarkSunTemple", "#AncientScience", "#Sanatan", "#Sundial", "#Shorts", "#ViralFacts"],
        "tags": ["Konark Sun Temple", "Ancient Sundial", "Indian Temple Science", "Shorts"],
    },
    {
        "id": "gen_hampi_musical_pillars",
        "sub_niche": "Sanatan Temples & Acoustics",
        "title": "Hampi's Musical Stone Pillars That Play 7 Classical Notes",
        "hook": "Tap solid granite in this Indian temple and it sings like a tabla.",
        "angle": "Resonance engineering inside Vittala Temple's 56 Saregama pillars carved from single stone blocks.",
        "hook_score": 94,
        "curiosity_score": 95,
        "visual_3d_score": 92,
        "retention_score": 92,
        "rpm_score": 89,
        "hashtags": ["#Hampi", "#MusicalPillars", "#VittalaTemple", "#AncientAcoustics", "#Shorts"],
        "tags": ["Hampi Musical Pillars", "Vittala Temple", "Ancient Acoustics", "Sanatan"],
    },
    {
        "id": "gen_iron_pillar_delhi",
        "sub_niche": "Ancient Metallurgy",
        "title": "The 1,600-Year-Old Iron Pillar That Never Rusts",
        "hook": "1,600 monsoons later, this 6-ton iron pillar still refuses to rust.",
        "angle": "High-phosphorus passive misawite film forged by Gupta-era metallurgists.",
        "hook_score": 93,
        "curiosity_score": 92,
        "visual_3d_score": 90,
        "retention_score": 91,
        "rpm_score": 91,
        "hashtags": ["#IronPillar", "#AncientMetallurgy", "#IndiaFacts", "#ScienceShorts", "#Shorts"],
        "tags": ["Delhi Iron Pillar", "Rustproof Iron", "Ancient Indian Science"],
    },
    {
        "id": "gen_brihadeeswarar_shadow",
        "sub_niche": "Sanatan Temples & Ideologies",
        "title": "The 80-Ton Granite Capstone Lifted 216 Feet Without Cranes",
        "hook": "How did builders lift 80 tons of solid granite 21 stories high in 1010 AD?",
        "angle": "Brihadeeswarar Temple's 6-kilometer earthen ramp and interlocking stone physics.",
        "hook_score": 92,
        "curiosity_score": 93,
        "visual_3d_score": 94,
        "retention_score": 90,
        "rpm_score": 88,
        "hashtags": ["#BrihadeeswararTemple", "#CholaDynasty", "#AncientEngineering", "#Shorts"],
        "tags": ["Brihadeeswarar Temple", "Thanjavur", "Ancient Engineering"],
    },
    {
        "id": "gen_stepwell_chand_baori",
        "sub_niche": "Ancient Hydro-Tech",
        "title": "3,500 Symmetrical Steps Built to Beat 50°C Desert Heat",
        "hook": "Walk down these geometric steps and the temperature drops by 6 degrees.",
        "angle": "Chand Baori stepwell's inverted pyramid cooling and water-harvesting geometry.",
        "hook_score": 90,
        "curiosity_score": 91,
        "visual_3d_score": 95,
        "retention_score": 89,
        "rpm_score": 87,
        "hashtags": ["#ChandBaori", "#Stepwell", "#AncientTech", "#Geometry", "#Shorts"],
        "tags": ["Chand Baori", "Stepwell", "Ancient Cooling", "Architecture"],
    },
    {
        "id": "gen_vedic_speed_of_light",
        "sub_niche": "Sanatan Ideologies & Astronomy",
        "title": "Sayana's 14th-Century Verse Matching the Speed of Light",
        "hook": "A 600-year-old Sanskrit verse calculated light speed before telescopes existed.",
        "angle": "Rigveda commentary by Sayana and ancient units of yojana and nimisha.",
        "hook_score": 91,
        "curiosity_score": 92,
        "visual_3d_score": 88,
        "retention_score": 90,
        "rpm_score": 88,
        "hashtags": ["#Sanatan", "#SpeedOfLight", "#AncientAstronomy", "#Vedas", "#Shorts"],
        "tags": ["Speed of Light", "Sayana", "Vedic Astronomy", "Ancient India"],
    },
    {
        "id": "gen_neutron_star_spoon",
        "sub_niche": "Latest Space Facts",
        "title": "Why One Teaspoon of a Neutron Star Weighs 4 Billion Tons",
        "hook": "Drop one spoon of this star on Earth and it punches straight through the planet.",
        "angle": "Extreme gravitational collapse packing solar masses into a 20km sphere.",
        "hook_score": 93,
        "curiosity_score": 91,
        "visual_3d_score": 94,
        "retention_score": 89,
        "rpm_score": 92,
        "hashtags": ["#SpaceFacts", "#NeutronStar", "#Astrophysics", "#ScienceShorts", "#Shorts"],
        "tags": ["Neutron Star", "Space Facts", "Astrophysics", "Shorts"],
    },
    {
        "id": "gen_antikythera_computer",
        "sub_niche": "Ancient Tech",
        "title": "The 2,000-Year-Old Bronze Analog Computer Found Underwater",
        "hook": "Divers pulled a 30-gear bronze computer out of a 2,000-year-old shipwreck.",
        "angle": "Antikythera mechanism predicting eclipses and planetary orbits.",
        "hook_score": 89,
        "curiosity_score": 90,
        "visual_3d_score": 91,
        "retention_score": 88,
        "rpm_score": 91,
        "hashtags": ["#Antikythera", "#AncientTech", "#HistoryFacts", "#Shorts"],
        "tags": ["Antikythera Mechanism", "Ancient Computer", "Archaeology"],
    },
    {
        "id": "gen_deep_ocean_time",
        "sub_niche": "Latest Science Facts",
        "title": "Why Deep Sea Divers Age Microseconds Slower Than You",
        "hook": "Gravity literally slows down your wristwatch when you stand on the beach.",
        "angle": "Einstein's gravitational time dilation proven by optical atomic clocks.",
        "hook_score": 88,
        "curiosity_score": 89,
        "visual_3d_score": 87,
        "retention_score": 88,
        "rpm_score": 90,
        "hashtags": ["#PhysicsFacts", "#TimeDilation", "#ScienceShorts", "#Shorts"],
        "tags": ["Time Dilation", "Einstein", "Atomic Clock", "Science"],
    },
]

KIDS_TOPIC_BANK: list[dict] = [
    {
        "id": "kids_cosmo_planet_bounce",
        "sub_niche": "Kids 3D Space Adventure",
        "title": "Cosmo the Little Comet: Why Planets Don't Fall Down",
        "hook": "Meet Cosmo, a tiny glowing comet who wondered why planets float in space!",
        "angle": "Playful 3D space adventure where Cosmo visits bouncy Moon, ringed Saturn, and sunny Earth to learn gravity.",
        "hook_score": 97,
        "curiosity_score": 96,
        "visual_3d_score": 99,
        "retention_score": 97,
        "rpm_score": 89,
        "hashtags": [
            "#KidsLearning", "#SpaceForKids", "#3DAnimation", "#KidsShorts",
            "#SolarSystem", "#FunScience", "#BedtimeStory", "#YouTubeKids",
            "#Shorts", "#AnimatedStory", "#PreschoolLearning", "#Cute3D"
        ],
        "tags": [
            "Space for Kids", "Solar System Story", "Kids 3D Animation", "Cosmo the Comet",
            "Why Planets Float", "Kids Science Shorts", "Children Entertainment"
        ],
    },
    {
        "id": "kids_dino_lost_roar",
        "sub_niche": "Kids Dinosaur Story",
        "title": "Bloop the Baby Triceratops Who Found His Friendly Roar",
        "hook": "Everyone in Dino Valley could roar loud, except little Bloop who only squeaked!",
        "angle": "Heartwarming 3D dino adventure teaching kindness and confidence.",
        "hook_score": 95,
        "curiosity_score": 93,
        "visual_3d_score": 95,
        "retention_score": 95,
        "rpm_score": 87,
        "hashtags": ["#DinosaursForKids", "#KidsStory", "#3DKids", "#Shorts", "#YouTubeKids"],
        "tags": ["Baby Dinosaur", "Kids Moral Story", "Triceratops", "Kids Shorts"],
    },
    {
        "id": "kids_rainbow_drop",
        "sub_niche": "Kids Nature Magic",
        "title": "How One Raindrop Paints a Giant Rainbow in the Sky",
        "hook": "Ever wondered where a rainbow hides before the sun comes out?",
        "angle": "A cheerful water droplet bounces through sunlight like a crystal prism.",
        "hook_score": 94,
        "curiosity_score": 94,
        "visual_3d_score": 94,
        "retention_score": 93,
        "rpm_score": 86,
        "hashtags": ["#Rainbow", "#KidsScience", "#NatureForKids", "#Shorts"],
        "tags": ["How Rainbows Form", "Kids Science", "Colorful Animation"],
    },
    {
        "id": "kids_sleepy_moon",
        "sub_niche": "Kids Bedtime Wonder",
        "title": "Why the Moon Changes Shape Every Night Like a Magic Cookie",
        "hook": "Who keeps taking tiny bites out of the glowing moon every week?",
        "angle": "Playful 3D moon phases story with smiling stars and Earth.",
        "hook_score": 93,
        "curiosity_score": 92,
        "visual_3d_score": 93,
        "retention_score": 92,
        "rpm_score": 85,
        "hashtags": ["#MoonPhases", "#BedtimeFacts", "#KidsSpace", "#Shorts"],
        "tags": ["Moon Phases for Kids", "Space Story", "Kids Learning"],
    },
    {
        "id": "kids_ocean_glow",
        "sub_niche": "Kids Ocean Adventure",
        "title": "Sparkle the Baby Octopus and the Glowing Deep-Sea Party",
        "hook": "Way down where sunlight never reaches, ocean creatures carry their own flashlights!",
        "angle": "Bioluminescent underwater 3D adventure with friendly sea creatures.",
        "hook_score": 92,
        "curiosity_score": 93,
        "visual_3d_score": 94,
        "retention_score": 91,
        "rpm_score": 86,
        "hashtags": ["#OceanForKids", "#Bioluminescence", "#KidsShorts", "#Shorts"],
        "tags": ["Deep Sea Animals", "Kids Ocean Story", "Glowing Fish"],
    },
    {
        "id": "kids_bee_dance",
        "sub_niche": "Kids Animal Facts",
        "title": "Why Honeybees Do a Secret Wiggle Dance for Their Friends",
        "hook": "Did you know bees talk to each other by doing a funny dance?",
        "angle": "3D flower meadow where a cute bee maps out nectar with a waggle dance.",
        "hook_score": 91,
        "curiosity_score": 91,
        "visual_3d_score": 90,
        "retention_score": 90,
        "rpm_score": 85,
        "hashtags": ["#Honeybee", "#AnimalFactsForKids", "#KidsShorts", "#Shorts"],
        "tags": ["Bee Waggle Dance", "Kids Animal Facts", "Nature Shorts"],
    },
    {
        "id": "kids_robot_manners",
        "sub_niche": "Kids Fun Robot",
        "title": "Beep-Boop the Clumsy Robot Learns to Share Toys",
        "hook": "Beep-Boop had 100 shiny gears, but zero friends until one rainy afternoon!",
        "angle": "Colorful 3D toy-room adventure about sharing and teamwork.",
        "hook_score": 90,
        "curiosity_score": 89,
        "visual_3d_score": 92,
        "retention_score": 91,
        "rpm_score": 84,
        "hashtags": ["#RobotStory", "#KidsMoral", "#3DCartoon", "#Shorts"],
        "tags": ["Robot Story for Kids", "Sharing Story", "Kids Animation"],
    },
    {
        "id": "kids_volcano_fizz",
        "sub_niche": "Kids Science Fun",
        "title": "Why Volcanoes Burp Like a Giant Bottle of Fizzy Soda",
        "hook": "What happens when Earth shakes a giant underground soda bottle?",
        "angle": "Kid-safe 3D volcano cross-section explaining magma bubbles playfully.",
        "hook_score": 91,
        "curiosity_score": 92,
        "visual_3d_score": 91,
        "retention_score": 89,
        "rpm_score": 86,
        "hashtags": ["#VolcanoForKids", "#KidsScience", "#FunFacts", "#Shorts"],
        "tags": ["Volcano Explained for Kids", "Science Shorts", "Kids"],
    },
    {
        "id": "kids_butterfly_wings",
        "sub_niche": "Kids Nature",
        "title": "The Tiny Caterpillar Who Dreamed of Touching the Clouds",
        "hook": "Pip was the smallest caterpillar in the garden, until he took a cozy nap!",
        "angle": "Colorful 3D metamorphosis story celebrating patience and growth.",
        "hook_score": 89,
        "curiosity_score": 88,
        "visual_3d_score": 90,
        "retention_score": 90,
        "rpm_score": 84,
        "hashtags": ["#Butterfly", "#KidsStory", "#NatureMagic", "#Shorts"],
        "tags": ["Caterpillar to Butterfly", "Kids Story", "Nature"],
    },
    {
        "id": "kids_gravity_apples",
        "sub_niche": "Kids Science",
        "title": "Why Don't People on the Bottom of Earth Fall Into Space?",
        "hook": "If Earth is a giant round ball, why don't penguins slide right off?",
        "angle": "Playful 3D Earth-magnet explanation of gravity pulling toward the center.",
        "hook_score": 90,
        "curiosity_score": 92,
        "visual_3d_score": 91,
        "retention_score": 89,
        "rpm_score": 85,
        "hashtags": ["#GravityForKids", "#EarthFacts", "#KidsLearning", "#Shorts"],
        "tags": ["Gravity for Kids", "Earth Facts", "Kids Science"],
    },
]


def _score_topic(raw: dict, category: str) -> TopicCandidate:
    total = round(
        raw["hook_score"] * 0.28
        + raw["curiosity_score"] * 0.22
        + raw["visual_3d_score"] * 0.22
        + raw["retention_score"] * 0.18
        + raw["rpm_score"] * 0.10,
        2,
    )
    return TopicCandidate(
        id=raw["id"],
        category=category,
        sub_niche=raw["sub_niche"],
        title=raw["title"],
        hook=raw["hook"],
        angle=raw["angle"],
        hook_score=raw["hook_score"],
        curiosity_score=raw["curiosity_score"],
        visual_3d_score=raw["visual_3d_score"],
        retention_score=raw["retention_score"],
        rpm_score=raw["rpm_score"],
        total_score=total,
        hashtags=raw["hashtags"],
        tags=raw["tags"],
    )


def select_daily_topics(output_json: Path | None = None) -> dict:
    """Rank Top 10 General & Top 10 Kids topics and pick the #1 winner from each."""
    general_ranked = sorted(
        [_score_topic(t, "general") for t in GENERAL_TOPIC_BANK],
        key=lambda x: x.total_score,
        reverse=True,
    )[:10]

    kids_ranked = sorted(
        [_score_topic(t, "kids") for t in KIDS_TOPIC_BANK],
        key=lambda x: x.total_score,
        reverse=True,
    )[:10]

    report = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "date_local": dt.date.today().isoformat(),
        "top_10_general": [asdict(t) for t in general_ranked],
        "top_10_kids": [asdict(t) for t in kids_ranked],
        "selected": {
            "general": asdict(general_ranked[0]),
            "kids": asdict(kids_ranked[0]),
        },
    }

    if output_json is not None:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    return report


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "output" / "daily_topics.json"
    res = select_daily_topics(out)
    print(f"Selected General #1: {res['selected']['general']['title']} ({res['selected']['general']['total_score']})")
    print(f"Selected Kids #1:    {res['selected']['kids']['title']} ({res['selected']['kids']['total_score']})")
