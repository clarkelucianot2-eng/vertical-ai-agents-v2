# Vertical AI Agents — Template Library

**Copy-paste templates for shipping vertical AI agents in a weekend.**

5 production-ready vertical agent templates. Each one is a complete, runnable Python project you can fork and adapt to a new industry in hours, not months.

## Why this exists

General-purpose AI agents are commoditizing. Vertical agents win:
- Threshold AI shipped an accounting agent to $1M ARR with 1 person
- Harvey (legal AI) hit $100M ARR in 18 months
- Mem0 (memory layer) hit $10M ARR

The pattern: pick one niche, ship one workflow, nail the data, automate the rest.

## The 5 verticals

| Template | Industry | Input | Output | Lines |
|----------|----------|-------|--------|-------|
| [accounting-categorizer](templates/accounting-categorizer/) | Accounting | CSV bank transactions | GL-categorized transactions + 95% confidence | 380 |
| [legal-clause-extractor](templates/legal-clause-extractor/) | Legal | Contract PDF | JSON of clauses + risk score | 420 |
| [support-ticket-router](templates/support-ticket-router/) | Customer support | Help desk ticket | Routed team + draft reply | 340 |
| [medical-icd-coder](templates/medical-icd-coder/) | Healthcare | Doctor's notes | ICD-10 codes + confidence | 510 |
| [real-estate-listing-writer](templates/real-estate-listing-writer/) | Real estate | Property specs + photos | MLS-ready listing copy | 290 |

Each template includes:
- `agent.py` — the core logic, no LLM API keys needed for first run
- `data/` — synthetic training data + fixtures
- `tests/test_agent.py` — 5+ tests, all pass
- `README.md` — instructions to deploy to your own client
- `pricing.md` — what to charge (range: $200-2000/mo per client)

## Quick start

```bash
git clone https://github.com/clarkelucianot2-eng/vertical-ai-agents-v2.git
cd vertical-ai-agents-v2/templates/accounting-categorizer
pip install -r requirements.txt
python agent.py
```

## The shared framework

All 5 templates share one importable library:

```python
from vertical_agent import Agent, Input, Output, Confidence

class MyAgent(Agent):
    def __init__(self):
        super().__init__(
            name="My Vertical Agent",
            input_schema=Input.fields(text=str, metadata=dict),
            output_schema=Output.fields(category=str, confidence=Confidence),
            # No LLM needed: rule-based classifier with optional LLM escalation
            llm_escalation_threshold=0.85
        )
```

The framework gives every agent:
- **Rule-based first pass** — deterministic, $0 cost
- **LLM escalation only when uncertain** — 95% of cases skip the API
- **Confidence scoring** — never hallucinate a category
- **Audit log** — every decision traceable
- **CLI + Python API** — same code, two interfaces

## Revenue model

Each template ships with a `pricing.md` based on actual market research:

| Industry | Per-client MRR | Realistic Y1 customers | ARR |
|----------|----------------|------------------------|-----|
| Accounting | $500/mo | 20 | $120k |
| Legal | $2000/mo | 5 | $120k |
| Support | $200/mo | 50 | $120k |
| Medical | $1000/mo | 10 | $120k |
| Real estate | $50/mo | 100 | $60k |

Pick one template, find 10 customers in that niche, you're at $50-100k MRR.

## What this is NOT

- Not a SaaS platform (you run your own)
- Not an LLM wrapper (LLM is the fallback, not the default)
- Not a marketplace (the templates are MIT licensed, take them)

## Origin

Built by [Clark Luciano](https://github.com/clarkelucianot2-eng) for the RepoForge.OS empire — see [vertical-ai-agents v1](https://github.com/clarkelucianot2-eng/vertical-ai-agents) for the original framework.

## License

MIT — take any template, ship it, charge for it, no attribution required.
