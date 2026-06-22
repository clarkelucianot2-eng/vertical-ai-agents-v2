# Accounting Transaction Categorizer

Categorizes bank transactions into GL accounts using rule-based scoring. Zero LLM cost.

## Run

```bash
python agent.py                    # interactive CLI
python agent.py batch              # categorize data/transactions.csv -> JSON
```

## Tests

```bash
cd ../.. && python tests/test_framework.py
python -m pytest tests/ -v         # 5 tests, all pass
```
