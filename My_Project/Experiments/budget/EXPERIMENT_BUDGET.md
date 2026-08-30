# Experiment Budget

**Maximum budget:** USD 200  
**Current spend:** USD 0.00  
**Remaining:** USD 200.00  
**Status:** PROTECTED — no paid API calls during preparation

---

## Policy

- No GPT-4o research inference until explicit authorization
- All preparation tests use mocked responses
- Before any paid experiment: estimate cost, check remaining budget, block if exceeded

---

## Cost Log

See `api_cost_log.csv` for transaction records.

| run_id | date | provider | model | purpose | estimated_cost | actual_cost | cumulative |
|--------|------|----------|-------|---------|----------------|-------------|------------|
| — | — | — | — | No transactions | 0.00 | 0.00 | 0.00 |

---

## Authorization Gate

Formal API spend requires explicit command, e.g.:

```
AUTHORIZE EXPERIMENT E1
```
