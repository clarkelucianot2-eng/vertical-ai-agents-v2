# Medical ICD-10 Coder — Pricing

**Per-clinic: $1,000/month**

Charge $1,000/mo per small clinic or independent practice. A typical primary
care clinic codes 200-600 encounters per month. Your cost: $0 at this volume
(rule-based keyword scoring, no LLM calls).

**Y1: 10 clients = $120k ARR**

## Sales angle

Target independent primary care and specialty clinics (endocrinology,
cardiology) that outsource coding to a human coder or carry the burden
themselves. The pain is real: mis-coded encounters mean denied claims and
delayed revenue. A deterministic, audited first-pass coder that flags
uncertain cases for human review saves the coder hours and reduces denial
rate.

## Compliance disclaimer

This tool is an **assistive coding aid**, not a medical device and not a
substitute for review by a certified medical coder or the treating clinician.
Every coded encounter is logged in `audit.log` with the input note, predicted
code, and confidence score. Notes that do not clear the 0.95 confidence
threshold are returned with `needs_review=True` and MUST be reviewed by a
human coder before the code is submitted on a claim. Use of this tool in
connection with Protected Health Information (PHI) requires the deploying
organization to implement HIPAA-compliant infrastructure (BAA with the host,
encryption at rest and in transit, access logging, minimum-necessary access).
The authors make no warranty as to the accuracy, completeness, or
appropriateness of any code produced by this software for billing, clinical,
or medico-legal purposes.
