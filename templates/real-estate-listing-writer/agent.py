"""Real estate listing writer - generates MLS-ready copy from property specs."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input

LUXURY_KEYWORDS = {"pool", "wine cellar", "home theater", "gated community", "estate", "tennis court", "waterfront", "water view"}
FAMILY_KEYWORDS = {"fenced yard", "top school", "playroom", "family room", "kid-friendly", "safe area", "cul-de-sac"}
MODERN_KEYWORDS = {"renovated", "smart home", "open floor plan", "minimalist", "sleek", "contemporary", "updated kitchen"}
CHARM_KEYWORDS = {"historic", "original hardwood", "fireplace", "crown molding", "vintage", "character home"}


def detect_style(text: str, features: list) -> str:
    all_features = " ".join(str(f) for f in features).lower() + " " + text.lower()
    if any(kw in all_features for kw in LUXURY_KEYWORDS):
        return "luxury"
    if any(kw in all_features for kw in FAMILY_KEYWORDS):
        return "family-friendly"
    if any(kw in all_features for kw in MODERN_KEYWORDS):
        return "modern"
    if any(kw in all_features for kw in CHARM_KEYWORDS):
        return "charming-historic"
    return "standard"


def write_listing(spec: dict) -> dict:
    """spec keys: address, beds, baths, sqft, lot_size, year_built, features, neighborhood, price"""
    text = json.dumps(spec)
    style = detect_style(text, spec.get("features", []))

    beds = spec.get("beds", 0)
    baths = spec.get("baths", 0)
    sqft = spec.get("sqft", 0)
    year = spec.get("year_built", "")
    address = spec.get("address", "")
    neighborhood = spec.get("neighborhood", "")
    price = spec.get("price", "")
    features = spec.get("features", [])

    if style == "luxury":
        headline = "Exquisite " + str(beds) + "-Bedroom Estate in " + (neighborhood or "Premier Location")
        opener = "Discover unparalleled luxury in this stunning " + str(beds) + "-bedroom, " + str(baths) + "-bath residence."
        body = ("Spanning " + str(sqft) + " square feet of meticulously designed living space, "
                "this property represents the pinnacle of refined living. " +
                "Every detail has been thoughtfully curated, from the " + ", ".join(features[:3]) + " " +
                "to the breathtaking surroundings. " +
                "Priced at $" + str(price) + ", this is a rare opportunity to own a truly exceptional home.")
        social = "Live exceptionally. " + str(beds) + "BD/" + str(baths) + "BA, " + str(sqft) + " sqft. " + (address or "Private listing.")
    elif style == "family-friendly":
        headline = "Charming " + str(beds) + "-Bedroom Family Home in " + (neighborhood or "a Great Neighborhood")
        opener = "Welcome home to this inviting " + str(beds) + "-bedroom, " + str(baths) + "-bathroom property."
        body = ("With " + str(sqft) + " square feet of comfortable living space, "
                "there's room for everyone. " +
                "The " + ", ".join(features[:3]) + " " +
                "make this the perfect setting for making memories. " +
                "Located in " + (neighborhood or "a welcoming community") + ", " +
                "this home is listed at $" + str(price) + ".")
        social = "Where memories begin. " + str(beds) + "BD/" + str(baths) + "BA family home in " + (neighborhood or "your favorite neighborhood") + "."
    elif style == "modern":
        headline = "Stunning Modern " + str(beds) + "-Bedroom in " + (neighborhood or "the Heart of the City")
        opener = "Contemporary elegance meets functional design in this " + str(beds) + "-bedroom, " + str(baths) + "-bath property."
        body = ("This " + str(sqft) + "-square-foot residence showcases " +
                "modern living at its finest, featuring " + ", ".join(features[:3]) + ". " +
                "Built with today's lifestyle in mind, this home offers the perfect blend of style and comfort. " +
                "Available for $" + str(price) + ".")
        social = "Modern living, redefined. " + str(beds) + "BD/" + str(baths) + "BA. " + str(sqft) + " sqft of pure style."
    elif style == "charming-historic":
        headline = "Beautiful Historic " + str(beds) + "-Bedroom in " + (neighborhood or "a Storied District")
        opener = "Step back in time in this character-filled " + str(beds) + "-bedroom, " + str(baths) + "-bath home."
        body = ("This " + str(sqft) + "-square-foot gem features " +
                "original details and timeless charm, including " + ", ".join(features[:3]) + ". " +
                "Built in " + str(year) + " and lovingly maintained, this property is a rare find. " +
                "Offered at $" + str(price) + ".")
        social = "Historic charm, modern living. " + str(beds) + "BD/" + str(baths) + "BA in " + (neighborhood or "a beloved historic district") + "."
    else:
        headline = str(beds) + "-Bedroom, " + str(baths) + "-Bath Home in " + (neighborhood or "Convenient Location")
        opener = "Welcome to this lovely " + str(beds) + "-bedroom, " + str(baths) + "-bathroom property."
        body = ("Featuring " + str(sqft) + " square feet of living space, " +
                "this home includes " + ", ".join(features[:3]) + ". " +
                "Located in " + (neighborhood or "a desirable area") + ", " +
                "this property is listed at $" + str(price) + ".")
        social = "Your new home awaits. " + str(beds) + "BD/" + str(baths) + "BA, " + str(sqft) + " sqft."

    description = opener + " " + body
    highlights = features[:5] if features else ["Great location", "Move-in ready", "Priced to sell"]
    return {
        "address": address,
        "style": style,
        "headline": headline,
        "description": description,
        "highlights": highlights,
        "social_caption": social,
    }


if __name__ == "__main__":
    sample = {
        "address": "123 Main St",
        "beds": 4,
        "baths": 3,
        "sqft": 2800,
        "lot_size": "0.25 acres",
        "year_built": 1995,
        "features": ["pool", "wine cellar", "home theater", "gated community"],
        "neighborhood": "Beverly Hills",
        "price": "2,500,000",
    }
    print(json.dumps(write_listing(sample), indent=2))
