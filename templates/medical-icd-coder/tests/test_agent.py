"""Tests for medical ICD-10 coder."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from agent import agent, code_note, code_batch, ICD_CODES
from vertical_agent import Input


def test_diabetes_codes_e11():
    r = code_note("Patient with type 2 diabetes, on metformin, A1c 8.1")
    assert r["category"] == "diabetes"
    assert r["icd10_code"] == "E11.9"
    assert r["confidence"] >= 0.95
    assert r["needs_review"] is False
    print("OK diabetes -> E11.9")


def test_hypertension_codes_i10():
    r = code_note("Hypertension, BP 152/94, lisinopril 20mg daily")
    assert r["category"] == "hypertension"
    assert r["icd10_code"] == "I10"
    assert r["needs_review"] is False
    print("OK hypertension -> I10")


def test_migraine_codes_g43():
    r = code_note("Severe migraine with aura and photophobia")
    assert r["category"] == "migraine"
    assert r["icd10_code"] == "G43.909"
    assert r["needs_review"] is False
    print("OK migraine -> G43.909")


def test_low_confidence_flagged_for_review():
    # Vague note with no clear ICD keyword should NOT auto-code.
    r = code_note("Patient reports feeling generally unwell")
    assert r["needs_review"] is True
    assert r["confidence"] < 0.95
    print("OK low-confidence note flagged for review")


def test_batch_from_fixture():
    notes = json.loads(
        (Path(__file__).resolve().parents[1] / "data" / "clinical_notes.json").read_text()
    )
    out = code_batch(notes)
    assert len(out) == 10
    cats = {o["category"] for o in out}
    # Spot-check that the high-confidence rows each map to a valid code.
    high_conf = [o for o in out if not o["needs_review"]]
    assert all(o["icd10_code"] in ICD_CODES.values() for o in high_conf)
    # We expect at least these 8 categories represented across the fixture.
    assert "diabetes" in cats
    assert "hypertension" in cats
    assert "migraine" in cats
    print(f"OK batch: {len(out)} notes, {len(high_conf)} high-confidence")


if __name__ == "__main__":
    test_diabetes_codes_e11()
    test_hypertension_codes_i10()
    test_migraine_codes_g43()
    test_low_confidence_flagged_for_review()
    test_batch_from_fixture()
    print("\nAll 5 medical ICD-10 tests passed.")
