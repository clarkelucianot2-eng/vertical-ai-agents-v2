"""Tests for real estate listing writer."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import write_listing, detect_style
from vertical_agent import Input


def test_luxury_listing():
    spec = {"beds": 5, "baths": 6, "sqft": 7500,
            "features": ["pool", "wine cellar", "gated community"],
            "neighborhood": "Beverly Hills", "price": "8,500,000"}
    out = write_listing(spec)
    assert out["style"] == "luxury"
    assert len(out["description"]) > 100
    assert "Estate" in out["headline"] or "luxury" in out["headline"].lower()
    print("OK luxury")


def test_family_friendly_listing():
    spec = {"beds": 4, "baths": 3, "sqft": 2400,
            "features": ["fenced yard", "playroom", "near top school"],
            "neighborhood": "Maple Grove", "price": "650,000"}
    out = write_listing(spec)
    assert out["style"] == "family-friendly"
    print("OK family_friendly")


def test_modern_listing():
    spec = {"beds": 3, "baths": 2, "sqft": 1800,
            "features": ["renovated", "smart home", "open floor plan"],
            "neighborhood": "Downtown", "price": "925,000"}
    out = write_listing(spec)
    assert out["style"] == "modern"
    print("OK modern")


def test_charming_historic_listing():
    spec = {"beds": 4, "baths": 2, "sqft": 2600, "year_built": 1925,
            "features": ["original hardwood", "fireplace", "crown molding"],
            "neighborhood": "Old Town", "price": "875,000"}
    out = write_listing(spec)
    assert out["style"] == "charming-historic"
    print("OK charming_historic")


def test_listing_has_required_fields():
    spec = {"beds": 3, "baths": 2, "sqft": 1500, "features": [], "neighborhood": "X", "price": "300,000"}
    out = write_listing(spec)
    for k in ("headline", "description", "highlights", "social_caption", "style"):
        assert k in out, "missing key: " + k
    assert isinstance(out["highlights"], list)
    assert len(out["highlights"]) >= 1
    print("OK required_fields")


if __name__ == "__main__":
    test_luxury_listing()
    test_family_friendly_listing()
    test_modern_listing()
    test_charming_historic_listing()
    test_listing_has_required_fields()
    print("\nAll 5 real estate tests passed.")
