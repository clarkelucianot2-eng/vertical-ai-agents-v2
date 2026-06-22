"""Tests for support ticket router."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import agent, route_ticket
from vertical_agent import Input


def test_billing():
    r = agent.run(Input(text="I was charged twice, please refund"))
    assert r.category == "billing"
    print("OK billing")


def test_tech_support():
    r = agent.run(Input(text="App keeps crashing with error 500"))
    assert r.category == "tech_support"
    print("OK tech_support")


def test_sales():
    r = agent.run(Input(text="I need an enterprise quote for 50 seats"))
    assert r.category == "sales"
    print("OK sales")


def test_onboarding():
    r = agent.run(Input(text="How do I get started? I am new here."))
    assert r.category == "onboarding"
    print("OK onboarding")


def test_route_ticket_has_draft_reply():
    out = route_ticket("I was double-charged this month")
    assert out["team"] == "billing"
    assert "billing" in out["draft_reply"].lower() or "invoice" in out["draft_reply"].lower()
    print("OK route_ticket_with_draft")


if __name__ == "__main__":
    test_billing()
    test_tech_support()
    test_sales()
    test_onboarding()
    test_route_ticket_has_draft_reply()
    print("\nAll 5 support tests passed.")
