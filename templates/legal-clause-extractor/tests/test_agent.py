"""Tests for legal clause extractor."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import agent, extract_clauses
from vertical_agent import Input


def test_termination_clause():
    r = agent.run(Input(text="Either party may terminate this Agreement upon 30 days notice."))
    assert r.category == "termination"
    print("OK termination")


def test_ip_assignment():
    r = agent.run(Input(text="All work product is work made for hire and Contractor assigns all rights to Client."))
    assert r.category == "ip_assignment"
    print("OK ip_assignment")


def test_non_compete():
    r = agent.run(Input(text="Contractor shall not compete with Client for 12 months after termination."))
    assert r.category == "non_compete"
    print("OK non_compete")


def test_liability_with_risk_boost():
    r = agent.run(Input(text="Limitation of liability: cap at fees paid in last 3 months."))
    assert r.category == "liability"
    assert r.confidence >= 0.5
    print("OK liability")


def test_extract_clauses_from_sample():
    sample = (Path(__file__).parent.parent / "data" / "sample-contract.txt").read_text()
    clauses = extract_clauses(sample)
    assert len(clauses) >= 5
    cats = {c["category"] for c in clauses}
    assert "termination" in cats
    assert "non_compete" in cats
    print("OK extract_clauses found " + str(len(clauses)) + " clauses")


if __name__ == "__main__":
    test_termination_clause()
    test_ip_assignment()
    test_non_compete()
    test_liability_with_risk_boost()
    test_extract_clauses_from_sample()
    print("\nAll 5 legal tests passed.")
