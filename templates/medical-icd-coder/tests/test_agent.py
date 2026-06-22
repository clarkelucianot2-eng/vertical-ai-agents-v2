"""Tests for medical ICD-10 coder."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import agent, code_note
from vertical_agent import Input


def test_diabetes_type2():
    r = agent.run(Input(text="Patient with type 2 diabetes, on metformin"))
    assert r.category == "E11.9", "expected E11.9 got " + str(r.category)
    print("OK diabetes_type2")


def test_hypertension():
    r = agent.run(Input(text="High blood pressure, BP 160/95, starting ACE inhibitor"))
    assert r.category == "I10", "expected I10 got " + str(r.category)
    print("OK hypertension")


def test_asthma():
    r = agent.run(Input(text="Asthma exacerbation, prescribed albuterol"))
    assert r.category.startswith("J45"), "expected J45.x got " + str(r.category)
    print("OK asthma")


def test_back_pain():
    r = agent.run(Input(text="Lower back pain for 3 weeks"))
    assert r.category.startswith("M54"), "expected M54.x got " + str(r.category)
    print("OK back_pain")


def test_code_note_low_confidence_flagged():
    out = code_note("Patient feels unwell, vague symptoms")
    assert "icd10_code" in out
    assert "needs_review" in out
    assert out["needs_review"] is True
    print("OK code_note_low_confidence")


if __name__ == "__main__":
    test_diabetes_type2()
    test_hypertension()
    test_asthma()
    test_back_pain()
    test_code_note_low_confidence_flagged()
    print("\nAll 5 medical tests passed.")
