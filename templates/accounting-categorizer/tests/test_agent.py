"""Tests for accounting categorizer."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import agent, categorize_batch
from vertical_agent import Input


def test_office_supplies():
    r = agent.run(Input(text="STAPLES #1234 Office Depot", metadata={}))
    assert r.category == "office_supplies"
    assert r.confidence >= 0.5
    print("OK office_supplies")


def test_software_saas():
    r = agent.run(Input(text="GITHUB INC", metadata={}))
    assert r.category == "software_saas"
    print("OK software_saas")


def test_travel():
    r = agent.run(Input(text="UBER TRIP HELP.UBER.COM", metadata={}))
    assert r.category == "travel"
    print("OK travel")


def test_income():
    r = agent.run(Input(text="STRIPE PAYOUT", metadata={}))
    assert r.category == "income"
    assert r.confidence > 0.5
    print("OK income")


def test_batch_from_csv():
    rows = list(csv.DictReader((Path(__file__).parent.parent / "data" / "transactions.csv").open()))
    out = categorize_batch(rows)
    assert len(out) == 10
    cats = {o["category"] for o in out}
    assert "software_saas" in cats
    assert "income" in cats
    assert "travel" in cats
    print("OK batch_from_csv")


import csv
if __name__ == "__main__":
    test_office_supplies()
    test_software_saas()
    test_travel()
    test_income()
    test_batch_from_csv()
    print("\nAll 5 accounting tests passed.")
