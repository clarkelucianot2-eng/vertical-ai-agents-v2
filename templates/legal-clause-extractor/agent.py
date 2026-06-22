"""Legal contract clause extractor - identifies clauses and scores risk."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input, KeywordClassifier

CLAUSE_TYPES = {
    "termination":    {"terminate": 1.5, "termination": 1.5, "either party may": 2.0, "30 days notice": 1.5},
    "indemnification":{"indemnify": 2.0, "hold harmless": 2.0, "defend against": 1.5},
    "liability":      {"limitation of liability": 2.0, "shall not be liable": 2.0, "consequential damages": 2.0, "cap": 1.0},
    "confidentiality":{"confidential": 1.5, "non-disclosure": 2.0, "proprietary information": 1.5, "trade secret": 1.5},
    "ip_assignment":  {"work made for hire": 2.0, "assigns all rights": 2.0, "intellectual property": 1.0, "moral rights": 1.5},
    "non_compete":    {"non-compete": 2.0, "non-competition": 2.0, "shall not compete": 2.0, "restrictive covenant": 1.5},
    "payment":        {"payment terms": 1.0, "net 30": 1.5, "net 60": 1.5, "late fee": 1.0, "invoice": 0.5},
    "warranty":       {"warrants": 1.5, "as is": 1.5, "merchantability": 2.0, "fitness for purpose": 1.5},
}

RISKY_TERMS = {
    "unlimited liability": 10,
    "perpetual": 5,
    "irrevocable": 5,
    "worldwide": 3,
    "exclusive": 4,
    "sole discretion": 6,
}

classifier = KeywordClassifier(CLAUSE_TYPES)


class LegalAgent(Agent):
    def classify(self, input_: Input):
        text = input_.text
        cat, conf = classifier.classify(text, default="other")
        text_lower = text.lower()
        risk = sum(w for kw, w in RISKY_TERMS.items() if kw in text_lower)
        reasoning = "clause: " + cat + ", risk score: " + str(risk)
        if risk >= 5:
            conf = min(1.0, conf + 0.3)
        return cat, conf, reasoning


agent = LegalAgent(
    name="Legal Clause Extractor",
    input_schema={"text": str, "metadata": dict},
    output_schema={"category": str, "confidence": float},
)


def extract_clauses(document):
    paragraphs = [p.strip() for p in document.split("\n\n") if p.strip() and len(p.strip()) > 50]
    out = []
    for p in paragraphs:
        result = agent.run(Input(text=p))
        d = result.__dict__.copy()
        d["paragraph_preview"] = p[:120]
        out.append(d)
    return out


if __name__ == "__main__":
    sample = (Path(__file__).parent / "data" / "sample-contract.txt").read_text()
    out = extract_clauses(sample)
    print(json.dumps(out, indent=2))
