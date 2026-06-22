"""Medical ICD-10 coder - codes doctor notes to billing codes (rule-based)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input, KeywordClassifier

# Simplified ICD-10 mapping for demo. Real one ships with full ICD-10-CM table.
ICD10 = {
    "diabetes":    {"type 1": "E10.9", "type 2": "E11.9", "unspecified": "E14.9"},
    "hypertension":{"essential": "I10", "secondary": "I15.9", "malignant": "I10"},
    "asthma":      {"mild intermittent": "J45.20", "moderate persistent": "J45.40", "severe": "J45.50"},
    "depression":  {"mild": "F32.0", "moderate": "F32.1", "severe": "F32.2"},
    "anxiety":     {"generalized": "F41.1", "panic": "F41.0", "unspecified": "F41.9"},
    "flu":         {"with pneumonia": "J11.0", "with other respiratory": "J11.1", "unspecified": "J11.1"},
    "back pain":   {"acute": "M54.50", "chronic": "M54.51", "low back": "M54.50"},
    "migraine":    {"with aura": "G43.109", "without aura": "G43.009", "unspecified": "G43.909"},
}

CONDITION_KEYWORDS = {
    "diabetes":    {"diabetes": 2.0, "type 1": 2.0, "type 2": 2.0, "blood sugar": 1.5, "a1c": 1.5, "insulin": 1.5},
    "hypertension":{"hypertension": 2.0, "high blood pressure": 2.0, "htn": 2.0},
    "asthma":      {"asthma": 2.0, "wheezing": 1.5, "inhaler": 1.5, "albuterol": 2.0},
    "depression":  {"depression": 2.0, "depressed": 1.5, "low mood": 1.5, "ssri": 1.5},
    "anxiety":     {"anxiety": 2.0, "anxious": 1.5, "panic": 1.5, "gad": 1.5},
    "flu":         {"flu": 2.0, "influenza": 2.0, "tamiflu": 2.0},
    "back pain":   {"back pain": 2.0, "lumbago": 1.5, "sciatica": 1.5, "herniated disc": 2.0},
    "migraine":    {"migraine": 2.0, "aura": 1.5, "sumatriptan": 2.0},
}

classifier = KeywordClassifier(CONDITION_KEYWORDS)


class MedicalAgent(Agent):
    def classify(self, input_: Input):
        text = input_.text.lower()
        condition, conf = classifier.classify(text, default="unspecified")
        sub_codes = ICD10.get(condition, {})
        code = "R69"  # unknown
        text_lower = text
        for sub, icd in sub_codes.items():
            if sub in text_lower:
                code = icd
                break
        else:
            if sub_codes:
                code = sub_codes.get("unspecified") or list(sub_codes.values())[0]
        reasoning = "condition: " + condition + ", code: " + code
        return code, max(conf, 0.5 if condition != "unspecified" else 0.0), reasoning


agent = MedicalAgent(
    name="Medical ICD-10 Coder",
    input_schema={"text": str, "metadata": dict},
    output_schema={"category": str, "confidence": float},
    llm_escalation_threshold=0.95,
)


def code_note(note):
    result = agent.run(Input(text=note))
    return {
        "note": note[:200],
        "icd10_code": result.category,
        "confidence": result.confidence,
        "needs_review": result.confidence < 0.7,
    }


if __name__ == "__main__":
    notes = [
        "Patient with type 2 diabetes, A1C of 8.2, on metformin",
        "45yo with hypertension, BP 160/95, starting ACE inhibitor",
        "Asthma exacerbation, prescribed albuterol inhaler",
        "Migraine with aura, sumatriptan 50mg PRN",
        "Lower back pain for 3 weeks, no radiation",
    ]
    for n in notes:
        print(json.dumps(code_note(n), indent=2))
        print("---")
