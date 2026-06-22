"""Medical ICD-10 coder.

Maps clinical notes to ICD-10 code categories using a high-confidence threshold.
Medical risk is real: low-confidence predictions are flagged for human review
rather than being passed to an LLM for autonomous escalation.
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input, KeywordClassifier


# Category -> ICD-10 code prefix (most common code in the family).
# Keyword weights are intentionally high so matches produce strong confidence.
ICD_RULES = {
    "diabetes": {
        "diabetes": 2.0, "type 2 diabetes": 2.5, "type ii diabetes": 2.5,
        "type 1 diabetes": 2.5, "t2dm": 2.5, "t1dm": 2.5, "hba1c": 1.5,
        "hyperglycemia": 1.5, "metformin": 1.5, "insulin": 1.0,
    },
    "hypertension": {
        "hypertension": 2.0, "high blood pressure": 2.5, "htn": 2.0,
        "elevated bp": 2.0, "antihypertensive": 1.5, "lisinopril": 1.5,
        "amlodipine": 1.5, "hypertensive": 1.5,
    },
    "asthma": {
        "asthma": 2.0, "reactive airway": 2.0, "wheezing": 1.5,
        "inhaler": 1.5, "albuterol": 1.5, "bronchospasm": 1.5,
        "exacerbation": 0.8,
    },
    "depression": {
        "depression": 2.0, "depressive": 1.5, "mdd": 2.0,
        "major depressive": 2.5, "low mood": 1.5, "anhedonia": 2.0,
        "sertraline": 1.5, "fluoxetine": 1.5, "lexapro": 1.5,
    },
    "anxiety": {
        "anxiety": 2.0, "anxious": 1.5, "panic": 1.5, "panic disorder": 2.5,
        "gad": 2.0, "generalized anxiety": 2.5, "worry": 0.8,
        "alprazolam": 1.5, "lorazepam": 1.0,
    },
    "flu": {
        "flu": 2.0, "influenza": 2.5, "flu-like": 2.0,
        "fever and cough": 1.5, "body aches": 1.0, "tamiflu": 2.0,
    },
    "back_pain": {
        "back pain": 2.5, "lower back": 2.0, "lumbar pain": 2.5,
        "sciatica": 2.5, "lumbago": 2.0, "herniated disc": 2.5,
        "spinal stenosis": 2.5,
    },
    "migraine": {
        "migraine": 2.5, "migraines": 2.5, "aura": 1.0,
        "severe headache": 1.5, "photophobia": 1.5, "sumatriptan": 2.0,
    },
}

# Map category -> representative ICD-10 code (the most common "unspecified" variant
# within the family). Specific subcodes (.x) require chart review, hence needs_review.
ICD_CODES = {
    "diabetes":     "E11.9",   # Type 2 diabetes mellitus without complications
    "hypertension": "I10",     # Essential (primary) hypertension
    "asthma":       "J45.909", # Unspecified asthma, uncomplicated
    "depression":   "F32.9",   # Major depressive disorder, single episode, unspecified
    "anxiety":      "F41.9",   # Anxiety disorder, unspecified
    "flu":          "J11.1",   # Influenza with other respiratory manifestations
    "back_pain":    "M54.50",  # Low back pain, unspecified
    "migraine":     "G43.909", # Migraine, unspecified, not intractable, without status migrainosus
}

classifier = KeywordClassifier(ICD_RULES)


class MedicalICDAgent(Agent):
    """ICD-10 coding agent.

    Confidence threshold is set very high (0.95) because medical coding errors
    carry real clinical and billing risk. Anything below that threshold is
    flagged needs_review=True and never escalated to an LLM (LLM hallucination
    in coding is worse than no code at all).
    """

    def classify(self, input_: Input):
        text = input_.text or ""
        # Allow metadata text to contribute (e.g. patient summary fields).
        if input_.metadata:
            text += " " + " ".join(str(v) for v in input_.metadata.values()
                                   if isinstance(v, str))
        cat, conf = classifier.classify(text, default="uncoded")
        reasoning = (
            f"keyword match -> {cat} ({ICD_CODES.get(cat, '?')})"
            if conf > 0 else "no ICD keyword hit"
        )
        return cat, conf, reasoning

    def run(self, input_: Input):
        # Override the parent run() to enforce our medical-specific safety policy.
        category, confidence, reasoning = self.classify(input_)
        needs_review = confidence < 0.95
        # Build a domain-specific output dict (the spec asked for {note, icd10_code,
        # confidence, needs_review}) without going through the generic Output class.
        result = {
            "note": input_.text,
            "icd10_code": ICD_CODES.get(category, "Z00.00"),  # Z00.00 = general exam, no dx
            "confidence": round(confidence, 4),
            "needs_review": needs_review,
            "category": category,
            "reasoning": reasoning,
        }
        # Still log for audit, using a synthetic Output.
        from vertical_agent import Output
        self.audit.record(self, input_, Output(
            category=category, confidence=confidence,
            reasoning=reasoning, escalated=False,
        ))
        return result


agent = MedicalICDAgent(
    name="Medical ICD-10 Coder",
    input_schema={"text": str, "metadata": dict},
    output_schema={"note": str, "icd10_code": str, "confidence": float, "needs_review": bool},
    llm_escalation_threshold=0.95,  # high bar — medical risk
)


def code_note(note: str, metadata: dict | None = None) -> dict:
    return agent.run(Input(text=note, metadata=metadata or {}))


def code_batch(notes: list[dict]) -> list[dict]:
    return [code_note(n.get("note", ""), n.get("metadata")) for n in notes]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "batch":
        in_json = Path(__file__).parent / "data" / "clinical_notes.json"
        out_json = Path(__file__).parent / "data" / "clinical_notes-coded.json"
        notes = json.loads(in_json.read_text())
        out = code_batch(notes)
        out_json.write_text(json.dumps(out, indent=2))
        print(f"Coded {len(out)} notes -> {out_json.name}")
    else:
        agent.run_cli()
