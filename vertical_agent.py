"""vertical_agent — shared framework for all 5 templates.

Rule-based first pass. LLM escalation only when uncertain. Confidence scoring always.
"""
from __future__ import annotations
import json, logging, re, time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Callable, Iterable

log = logging.getLogger("vertical_agent")


# -------- Input/Output schemas --------

@dataclass
class Input:
    text: str = ""
    metadata: dict = field(default_factory=dict)

    @classmethod
    def fields(cls, **kwargs) -> dict:
        return kwargs


@dataclass
class Output:
    category: str = ""
    confidence: float = 0.0
    reasoning: str = ""
    escalated: bool = False
    timestamp: float = field(default_factory=time.time)

    @classmethod
    def fields(cls, **kwargs) -> dict:
        return kwargs


# Use float as the type alias (confidence 0.0-1.0)
Confidence = float


# -------- Audit log --------

class AuditLog:
    def __init__(self, path: Path | None = None):
        self.path = path or Path.cwd() / "audit.log"
        self.records: list[dict] = []

    def record(self, decision: "Agent", input_: Input, output: Output) -> None:
        rec = {
            "agent": decision.name,
            "input": asdict(input_),
            "output": asdict(output),
        }
        self.records.append(rec)
        with self.path.open("a") as f:
            f.write(json.dumps(rec) + "\n")


# -------- The Agent base class --------

class Agent:
    """Base class. Subclass and override classify() with your domain rules."""

    def __init__(
        self,
        name: str,
        input_schema: dict,
        output_schema: dict,
        llm_escalation_threshold: float = 0.85,
        llm_fn: Callable[[str], str] | None = None,
        audit: AuditLog | None = None,
    ):
        self.name = name
        self.input_schema = input_schema
        self.output_schema = output_schema
        self.escalation_threshold = llm_escalation_threshold
        self.llm_fn = llm_fn  # pluggable LLM, defaults to None
        self.audit = audit or AuditLog()

    # Override this in your subclass
    def classify(self, input_: Input) -> tuple[str, float, str]:
        """Return (category, confidence, reasoning)."""
        raise NotImplementedError

    def maybe_escalate(self, category: str, confidence: float, input_: Input) -> tuple[str, float]:
        """If confidence < threshold and we have an LLM, escalate."""
        if confidence >= self.escalation_threshold:
            return category, confidence
        if self.llm_fn is None:
            return category, confidence
        try:
            llm_response = self.llm_fn(input_.text)
            new_category = llm_response.strip().split("\n")[0].strip()
            return new_category, 0.95  # trust the LLM if it answered
        except Exception as e:
            log.warning("LLM escalation failed: %s", e)
            return category, confidence

    def run(self, input_: Input) -> Output:
        category, confidence, reasoning = self.classify(input_)
        category, confidence = self.maybe_escalate(category, confidence, input_)
        escalated = confidence >= 0.95 and self.llm_fn is not None
        out = Output(category=category, confidence=confidence, reasoning=reasoning, escalated=escalated)
        self.audit.record(self, input_, out)
        return out

    # CLI
    def run_cli(self) -> None:
        print(f"{self.name} — type 'quit' to exit")
        while True:
            text = input("\n> ").strip()
            if text in ("quit", "exit", ""):
                break
            result = self.run(Input(text=text))
            print(json.dumps(asdict(result), indent=2))


# -------- A tiny helper for keyword-based classifiers --------

class KeywordClassifier:
    """Reusable keyword scorer with category weights."""

    def __init__(self, rules: dict[str, dict[str, float]]):
        # rules[category][keyword] = weight
        self.rules = rules
        self._compiled: dict[str, list[tuple[re.Pattern, float]]] = {
            cat: [(re.compile(rf"\b{re.escape(kw)}\b", re.IGNORECASE), w) for kw, w in kws.items()]
            for cat, kws in rules.items()
        }

    def score(self, text: str) -> dict[str, float]:
        scores = {cat: 0.0 for cat in self.rules}
        for cat, patterns in self._compiled.items():
            for pat, w in patterns:
                if pat.search(text):
                    scores[cat] += w
        return scores

    def classify(self, text: str, default: str = "unknown") -> tuple[str, float]:
        scores = self.score(text)
        if not scores or max(scores.values()) == 0:
            return default, 0.0
        total = sum(scores.values())
        best = max(scores, key=scores.get)
        return best, scores[best] / total if total > 0 else 0.0
