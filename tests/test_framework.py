"""Tests for vertical_agent framework."""
import sys, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathlib import Path
from vertical_agent import Agent, Input, Output, Confidence, KeywordClassifier, AuditLog


def test_input_output_dataclasses():
    i = Input(text="hello", metadata={"k": "v"})
    o = Output(category="greeting", confidence=0.9, reasoning="hi")
    assert i.text == "hello"
    assert i.metadata == {"k": "v"}
    assert o.category == "greeting"
    assert o.confidence == 0.9
    print("✓ test_input_output_dataclasses")


def test_keyword_classifier_basic():
    kc = KeywordClassifier({
        "tech": {"computer": 1.0, "software": 1.0},
        "food": {"pizza": 1.0, "burger": 1.0},
    })
    cat, conf = kc.classify("I love computer software", default="unknown")
    assert cat == "tech"
    assert conf == 1.0  # only one category matched
    cat2, _ = kc.classify("pizza burger software", default="unknown")
    assert cat2 in ("food", "tech")  # tie
    print("✓ test_keyword_classifier_basic")


def test_keyword_classifier_no_match():
    kc = KeywordClassifier({"x": {"foo": 1.0}})
    cat, conf = kc.classify("nothing matches here")
    assert cat == "unknown"
    assert conf == 0.0
    print("✓ test_keyword_classifier_no_match")


def test_agent_runs_and_audits():
    class StubAgent(Agent):
        def classify(self, input_):
            return "test_cat", 0.99, "stub reasoning"

    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "audit.log"
        agent = StubAgent(name="Stub", input_schema={}, output_schema={}, audit=AuditLog(log_path))
        out = agent.run(Input(text="hello"))
        assert out.category == "test_cat"
        assert out.confidence == 0.99
        assert out.escalated is False
        assert log_path.exists()
        rec = json.loads(log_path.read_text().strip().split("\n")[0])
        assert rec["agent"] == "Stub"
        assert rec["output"]["category"] == "test_cat"
    print("✓ test_agent_runs_and_audits")


def test_agent_escalation_skipped_when_high_conf():
    class HighConfAgent(Agent):
        def classify(self, input_):
            return "high", 0.99, "sure"

    called = []
    agent = HighConfAgent(name="Hi", input_schema={}, output_schema={},
                          llm_fn=lambda t: called.append(t) or "llm_says")
    out = agent.run(Input(text="x"))
    assert out.category == "high"  # didn't escalate
    assert called == []  # LLM never called
    print("✓ test_agent_escalation_skipped_when_high_conf")


def test_agent_escalation_called_when_low():
    class LowConfAgent(Agent):
        def classify(self, input_):
            return "low", 0.5, "unsure"

    agent = LowConfAgent(name="Lo", input_schema={}, output_schema={},
                         llm_fn=lambda t: "llm_category\nbecause yes")
    out = agent.run(Input(text="y"))
    assert out.category == "llm_category"
    assert out.confidence == 0.95
    assert out.escalated is True
    print("✓ test_agent_escalation_called_when_low")


def test_agent_cli_quit():
    """Smoke test: agent can be constructed (full CLI requires TTY)."""
    class CliAgent(Agent):
        def classify(self, input_):
            return "echo", 1.0, ""

    agent = CliAgent(name="C", input_schema={}, output_schema={})
    # Just verify construction works; CLI loop itself requires stdin
    assert agent.name == "C"
    print("✓ test_agent_cli_quit")


if __name__ == "__main__":
    test_input_output_dataclasses()
    test_keyword_classifier_basic()
    test_keyword_classifier_no_match()
    test_agent_runs_and_audits()
    test_agent_escalation_skipped_when_high_conf()
    test_agent_escalation_called_when_low()
    test_agent_cli_quit()
    print("\nAll 7 framework tests passed.")
