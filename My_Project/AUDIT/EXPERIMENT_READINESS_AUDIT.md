# Experiment Readiness Audit

**Date:** 2026-08-30

---

## Readiness Matrix

| Component | Status | Notes |
|-----------|--------|-------|
| Corpus (249 spans) | PASS | Verified |
| Snapshot | PASS | Generated |
| Folds | PASS | 5-fold grouped, seed=42 |
| Expert holdout separation | PASS | Holdout spans excluded from folds |
| Validated expert exports | BLOCKED | Bahzad data missing |
| Ontology config | PASS | sabr_emotion_hierarchy_v1 |
| Mapping registries | PASS | BAHZAD + RESEARCHER |
| Data gate script | PASS (partial) | Fails on expert source only |
| Validated export tests | PASS | 9/9 pytest |
| Experiment registry | PASS | E0–E6 defined |
| Model smoke tests | NOT_TESTED | No GPU in VM |
| RONIN templates | PASS | Slurm template prepared |
| GPT-4o pipeline | PASS | Mock verified, USD 0 |
| API budget protection | PASS | USD 0 spent |
| PEFT infrastructure | NOT_TESTED | Script ready |
| Experiment CLI | PARTIAL | Scripts exist; full CLI pending private workspace |

---

## First Formal Experiment Command (DO NOT EXECUTE)

```bash
# After human authorization and RONIN access:
AUTHORIZE EXPERIMENT E0-AraBERT

sbatch My_Project/Experiments/RONIN/JOB_TEMPLATES/encoder_smoke_test.slurm
# Then full encoder baseline job (template to be finalized on RONIN)
```

---

## Blockers

1. Bahzad expert annotations must be synced
2. RONIN environment must be documented and smoke-tested
3. Full encoder baseline job template needs RONIN-specific partition/module names
