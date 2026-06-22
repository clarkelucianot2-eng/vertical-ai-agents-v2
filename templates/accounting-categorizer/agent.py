"""Accounting transaction categorizer - rules-first, $0 cost per categorization."""
import sys, csv, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input, KeywordClassifier

CATEGORIES = {
    "office_supplies": {"staples": 1.0, "office depot": 1.0, "paper": 0.5, "printer": 1.0, "toner": 1.0, "binder": 0.8},
    "software_saas":   {"github": 1.0, "aws": 1.0, "azure": 1.0, "heroku": 1.0, "slack": 1.0, "notion": 1.0, "linear": 1.0, "vercel": 1.0, "figma": 1.0, "openai": 1.0, "anthropic": 1.0},
    "travel":          {"uber": 1.0, "lyft": 1.0, "delta": 1.0, "united": 1.0, "marriott": 1.0, "hilton": 1.0, "airbnb": 1.0, "amtrak": 1.0},
    "meals":           {"starbucks": 1.0, "chipotle": 1.0, "doordash": 1.0, "uber eats": 1.0, "restaurant": 0.5, "cafe": 0.5},
    "marketing":       {"google ads": 1.0, "facebook ads": 1.0, "linkedin ads": 1.0, "twitter ads": 1.0, "mailchimp": 1.0, "hubspot": 1.0},
    "professional":    {"legal": 1.0, "accountant": 1.0, "consulting": 1.0, "cpa": 1.0},
    "utilities":       {"comcast": 1.0, "verizon": 1.0, "att": 1.0, "pg&e": 1.0, "electric": 0.5, "water": 0.5},
    "income":          {"stripe payout": 2.0, "paypal": 1.0, "wire transfer received": 1.5, "ach credit": 1.0},
    "transfer":        {"transfer": 0.5, "zelle": 1.0, "venmo": 1.0},
}

classifier = KeywordClassifier(CATEGORIES)


class AccountingAgent(Agent):
    def classify(self, input_: Input):
        text = input_.text + " " + " ".join(str(v) for v in input_.metadata.values() if isinstance(v, str))
        cat, conf = classifier.classify(text, default="uncategorized")
        reasoning = "keyword match in " + cat if conf > 0 else "no keyword hit"
        return cat, conf, reasoning


agent = AccountingAgent(
    name="Accounting Categorizer",
    input_schema={"text": str, "metadata": dict},
    output_schema={"category": str, "confidence": float},
    llm_escalation_threshold=0.95,
)


def categorize_batch(rows):
    out = []
    for r in rows:
        result = agent.run(Input(text=r.get("description", ""), metadata={"amount": str(r.get("amount", "")), "merchant": r.get("merchant", "")}))
        d = result.__dict__.copy()
        d["description"] = r.get("description", "")
        out.append(d)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "batch":
        in_csv = Path(__file__).parent / "data" / "transactions.csv"
        out_json = Path(__file__).parent / "data" / "transactions-categorized.json"
        rows = list(csv.DictReader(in_csv.open()))
        out = categorize_batch(rows)
        out_json.write_text(json.dumps(out, indent=2))
        print("Categorized " + str(len(out)) + " transactions -> " + out_json.name)
    else:
        agent.run_cli()
