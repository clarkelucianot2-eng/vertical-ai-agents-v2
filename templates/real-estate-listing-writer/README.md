# Real Estate Listing Writer

Generates MLS-ready listing copy from a property spec dict. Pure template-based
— deterministic, no LLM cost, no hallucinated square footage. Tone is selected
automatically from the property's features.

## Run

```bash
python agent.py                    # interactive CLI
python agent.py batch              # render data/properties.json -> listings.json
```

## Tests

```bash
python tests/test_agent.py         # 5 tests, all pass
```

## Tone selection

| Tone            | Trigger features (any of)                                        |
|-----------------|-------------------------------------------------------------------|
| luxury          | pool, spa, wine cellar, home theater, smart home, waterfront, …  |
| family          | fenced yard, top-rated schools, finished basement, cul-de-sac, … |
| luxury_family   | both a luxury feature and a family feature                       |
| standard        | (default) — neutral move-in-ready copy                            |

## Input shape

```python
{
    "address": "123 Maple St",
    "beds": 4,
    "baths": 3,
    "sqft": 2400,
    "lot_size": "0.25 acre",
    "year_built": 2008,
    "features": ["fenced yard", "top-rated schools"],
    "neighborhood": "Cedar Park",
    "price": "$725,000",
    "property_type": "single-family home",  # optional
}
```

## Output shape

```json
{
  "headline": "Spacious 4-bedroom family home in Cedar Park",
  "description": "...200-300 word MLS description...",
  "highlights": ["4 bedrooms / 3 baths in top-rated school district", ...],
  "social_caption": "New on the market in Cedar Park ...",
  "tone": "family",
  "word_count": 215
}
```

## v2 follow-up

Direct **Zillow / Redfin** listing push is a planned v2 — the v1 produces
copy only and the agent copies it into the MLS manually. See `pricing.md`.
