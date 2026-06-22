# Medical ICD-10 Coder

Maps clinical notes to ICD-10 code families using a high-confidence
keyword classifier. Any prediction below the 0.95 confidence threshold is
flagged `needs_review=True` and must be reviewed by a human coder before
the code is submitted.

## Run

```bash
python agent.py                    # interactive CLI
python agent.py batch              # code data/clinical_notes.json -> JSON
```

## Tests

```bash
python tests/test_agent.py         # 5 tests, all pass
```

## Supported categories

| Category      | ICD-10  | Notes                                       |
|---------------|---------|---------------------------------------------|
| diabetes      | E11.9   | Type 2 DM, unspecified (covers E10/E11/E14) |
| hypertension  | I10     | Essential hypertension (covers I10/I15)     |
| asthma        | J45.909 | Unspecified asthma, uncomplicated           |
| depression    | F32.9   | MDD, single episode, unspecified            |
| anxiety       | F41.9   | Anxiety disorder, unspecified               |
| flu           | J11.1   | Influenza with respiratory manifestations   |
| back_pain     | M54.50  | Low back pain, unspecified                  |
| migraine      | G43.909 | Migraine, unspecified                       |

## Output shape

```json
{
  "note": "type 2 diabetes, A1c 8.2",
  "icd10_code": "E11.9",
  "confidence": 1.0,
  "needs_review": false,
  "category": "diabetes",
  "reasoning": "keyword match -> diabetes (E11.9)"
}
```

## ⚠️ Compliance warning

This is an **assistive coding aid only**. It is **not** a medical device and
**not** a substitute for review by a certified medical coder or the
treating clinician. Output with `needs_review=true` must always be reviewed
by a human before claim submission. Deploying this tool against PHI requires
HIPAA-compliant infrastructure (BAA, encryption, access logging). See
`pricing.md` for the full disclaimer.
