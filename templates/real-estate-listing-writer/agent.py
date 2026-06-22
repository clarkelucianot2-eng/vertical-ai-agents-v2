"""Real-estate MLS listing writer.

Pure template-based. Deterministic from property features + tone rules.
No LLM. Tone is selected by keyword rules: luxury features trigger an
upscale tone, family-oriented features trigger a family-friendly tone,
fallback is a neutral "move-in ready" tone.
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input


# Tone rules: which feature keywords select which tone.
LUXURY_FEATURES = {
    "pool", "spa", "wine cellar", "home theater", "tennis court",
    "gated", "estate", "chef's kitchen", "marble", "smart home",
    "rooftop", "waterfront", "ocean view", "private dock", "concierge",
}
FAMILY_FEATURES = {
    "fenced yard", "backyard", "playground", "top-rated schools",
    "family room", "bonus room", "finished basement", "cul-de-sac",
    "near parks", "school district", "kids", "children",
}


def detect_tone(features: list[str]) -> str:
    feats = {f.lower() for f in features}
    has_luxury = bool(feats & LUXURY_FEATURES)
    has_family = bool(feats & FAMILY_FEATURES)
    if has_luxury and has_family:
        return "luxury_family"
    if has_luxury:
        return "luxury"
    if has_family:
        return "family"
    return "standard"


# Headline templates by tone.
HEADLINE_TEMPLATES = {
    "luxury":       "Architectural {type} with resort-style amenities in {neighborhood}",
    "family":       "Spacious {beds}-bedroom family home in {neighborhood}",
    "luxury_family":"Estate-scale {type} on a family-friendly {neighborhood} block",
    "standard":     "Move-in ready {beds}BR/{baths}BA {type} in {neighborhood}",
}


# Sentence banks by tone. We compose these into a 200-300 word description.
DESCRIPTION_BANKS = {
    "luxury": [
        "A statement of refined living, this {type} offers an uncompromising blend of craftsmanship and comfort.",
        "Soaring ceilings and walls of glass invite natural light into expansive principal rooms.",
        "The chef's kitchen is anchored by premium appliances and finished with stone countertops and custom millwork.",
        "Resort-style amenities {luxury_amenities_phrase} create a private retreat from city life.",
        "The primary suite is a true sanctuary, with a spa-inspired bath and generous walk-in dressing room.",
        "Set within {neighborhood}, the home enjoys proximity to the area's most desirable dining, shopping, and cultural destinations.",
        "Smart-home automation controls lighting, climate, audio, and security from a single, discreet interface.",
        "A dedicated home office, gym, and guest wing accommodate every facet of modern living without compromise.",
        "Every finish has been curated, every system considered — this is a property designed to be experienced.",
    ],
    "family": [
        "Welcome to {neighborhood} — a place where families put down roots.",
        "This {beds}-bedroom, {baths}-bathroom {type} offers {sqft} square feet of thoughtful, functional space.",
        "The heart of the home is an open kitchen and family room that flows out to a fenced backyard — perfect for weekend brunches and weeknight dinners alike.",
        "Upstairs, generously sized bedrooms give everyone room to grow, and the finished basement adds flexible space for a playroom, homework nook, or home gym.",
        "Located in a top-rated school district and within walking distance of neighborhood parks, this is a home that supports the way your family actually lives.",
        "The two-car garage, ample storage, and separate laundry room keep daily logistics simple.",
        "Recent updates — new roof in 2022, replaced HVAC in 2023, and a refreshed kitchen — mean the big-ticket items are already handled.",
        "Weekends here look like backyard barbecues, bikes in the driveway, and easy walks to the elementary school just three blocks away.",
        "It's the kind of home where the kids can ride their bikes in the cul-de-sac and you still have a quiet office when you need one.",
    ],
    "luxury_family": [
        "Rarely does a property of this scale deliver both resort-caliber amenities and the warmth of a true family home.",
        "Set on a generous lot in {neighborhood}, this {type} spans approximately {sqft} square feet with {beds} bedrooms and {baths} baths.",
        "Downstairs, formal living and dining rooms transition to a chef's kitchen and a great room that opens to the backyard.",
        "Resort-style amenities {luxury_amenities_phrase} are balanced by family-friendly spaces — a fenced yard, dedicated study, and an upstairs bonus room.",
        "The primary suite offers a private retreat with spa-inspired finishes, while secondary bedrooms are sized for growing kids or long-term guests.",
        "Smart-home automation, climate-controlled wine storage, and a private screening room handle the adults' needs; the finished basement, sport court, and pool handle everyone else's.",
        "It's a property that works as beautifully for a black-tie dinner as it does for a Saturday morning soccer game.",
        "Set within a top-rated school district and minutes from neighborhood parks, the location supports the way your family lives year-round.",
    ],
    "standard": [
        "Welcome to {address} — a {beds}-bedroom, {baths}-bathroom {type} offering {sqft} square feet of well-proportioned living space.",
        "Built in {year_built}, the home has been carefully maintained and is ready for its next chapter.",
        "The main level features a bright living area, an efficient kitchen, and a dining space that opens to the backyard.",
        "Upstairs you'll find comfortable bedrooms with ample closet space and a clean, well-appointed full bath.",
        "A {lot_size} lot provides room to garden, entertain, or simply enjoy the outdoors.",
        "Conveniently located in {neighborhood}, with easy access to local schools, shopping, and commuter routes.",
        "Recent updates include fresh paint, refinished floors, and a new hot water heater, so the work has already been done.",
        "Storage is generous throughout, with a full basement, attic space, and a two-car garage that doubles as a workshop.",
        "Whether you're a first-time buyer or looking to rightsize, this is a home to see in person.",
        "The neighbors are welcoming, the street is quiet, and the commute into the city is straightforward — it's the kind of address that makes everyday life easier.",
    ],
}

# Sentence banks for highlights — short bullets.
HIGHLIGHT_TEMPLATES = {
    "luxury": [
        "Chef's kitchen with premium appliances",
        "Spa-inspired primary suite",
        "Resort-style amenities on site",
        "Premium finishes throughout",
        "Located in {neighborhood}",
    ],
    "family": [
        "{beds} bedrooms / {baths} baths in top-rated school district",
        "Fenced backyard with room to play",
        "Open kitchen + family room layout",
        "Finished basement flex space",
        "Convenient to {neighborhood} parks",
    ],
    "luxury_family": [
        "Estate-scale living in {neighborhood}",
        "{beds}BR / {baths}BA with resort amenities",
        "Chef's kitchen + formal entertaining spaces",
        "Fenced yard and family-friendly layout",
        "Spa-inspired primary suite",
    ],
    "standard": [
        "{beds}BR / {baths}BA / {sqft} sqft",
        "Built {year_built}",
        "Move-in ready condition",
        "{lot_size} lot",
        "Located in {neighborhood}",
    ],
}

# Social caption templates (single line, ~140 chars target).
SOCIAL_CAPTION_TEMPLATES = {
    "luxury":       "Just listed: a statement {type} in {neighborhood} with resort-style amenities. DM for a private showing.",
    "family":       "New on the market in {neighborhood} — {beds}BR/{baths}BA, fenced yard, top schools. Come see it this weekend!",
    "luxury_family":"Estate-scale living meets family-friendly layout in {neighborhood}. {beds}BR/{baths}BA, {sqft} sqft.",
    "standard":     "Just listed in {neighborhood}: {beds}BR/{baths}BA, {sqft} sqft, move-in ready. Open house Sunday.",
}


def _format(template: str, ctx: dict) -> str:
    try:
        return template.format(**ctx)
    except KeyError:
        return template


def _join_phrases(items: list[str]) -> str:
    if not items:
        return "throughout the property"
    if len(items) == 1:
        return "including " + items[0]
    return "including " + ", ".join(items[:-1]) + ", and " + items[-1]


class ListingWriterAgent(Agent):
    """Pure-template MLS listing writer. No LLM. Deterministic."""

    def classify(self, input_: Input):
        # Not really a classifier; we just produce a deterministic output dict.
        # The framework's run() returns an Output; we override run() to return
        # the spec's listing-shaped dict instead.
        spec = input_.metadata or {}
        return ("listing", 1.0, "deterministic template render")

    def run(self, input_: Input):
        spec = input_.metadata or {}
        features = spec.get("features", []) or []
        feats_lower = [f.lower() for f in features]
        tone = detect_tone(feats_lower)

        ctx = {
            "address":      spec.get("address", ""),
            "neighborhood": spec.get("neighborhood", "the neighborhood"),
            "beds":         spec.get("beds", 0),
            "baths":        spec.get("baths", 0),
            "sqft":         spec.get("sqft", 0),
            "lot_size":     spec.get("lot_size", ""),
            "year_built":   spec.get("year_built", ""),
            "type":         spec.get("property_type", "home"),
            "price":        spec.get("price", ""),
        }

        luxury_in_features = [f for f in features if f.lower() in LUXURY_FEATURES]
        ctx["luxury_amenities_phrase"] = _join_phrases(luxury_in_features) if luxury_in_features else "throughout the property"

        # Headline
        headline = _format(HEADLINE_TEMPLATES[tone], ctx)

        # Description: compose sentences from the bank until we hit 200-300 words.
        bank = DESCRIPTION_BANKS[tone]
        sentences = [_format(s, ctx) for s in bank]
        description = " ".join(sentences)

        # If we're short of 200 words, append a standard closing paragraph.
        word_count = len(description.split())
        if word_count < 200:
            closing = (
                "Offered at {price}. Schedule your private showing today."
            ).format(**ctx) if ctx.get("price") else "Schedule your private showing today."
            description = description + " " + closing

        # Highlights
        highlights = [_format(h, ctx) for h in HIGHLIGHT_TEMPLATES[tone]]

        # Social caption
        social_caption = _format(SOCIAL_CAPTION_TEMPLATES[tone], ctx)

        result = {
            "headline":       headline,
            "description":    description,
            "highlights":     highlights,
            "social_caption": social_caption,
            "tone":           tone,
            "word_count":     len(description.split()),
        }

        # Audit via the framework's Output.
        from vertical_agent import Output
        self.audit.record(self, input_, Output(
            category=tone, confidence=1.0,
            reasoning=f"deterministic render, {len(description.split())} words",
            escalated=False,
        ))
        return result


agent = ListingWriterAgent(
    name="Real Estate Listing Writer",
    input_schema={"text": str, "metadata": dict},
    output_schema={
        "headline": str, "description": str,
        "highlights": list, "social_caption": str,
    },
    llm_escalation_threshold=1.0,  # never escalate — deterministic only
)


def write_listing(spec: dict) -> dict:
    """Convenience wrapper. spec carries all property fields."""
    return agent.run(Input(text=spec.get("address", ""), metadata=spec))


def write_batch(specs: list[dict]) -> list[dict]:
    return [write_listing(s) for s in specs]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "batch":
        in_json = Path(__file__).parent / "data" / "properties.json"
        out_json = Path(__file__).parent / "data" / "listings.json"
        specs = json.loads(in_json.read_text())
        out = write_batch(specs)
        out_json.write_text(json.dumps(out, indent=2))
        print(f"Wrote {len(out)} listings -> {out_json.name}")
    else:
        agent.run_cli()
