# Provisional Snapshot and Folds Notice

**Date:** 2026-08-30

The following artifacts were generated from the **CURRENTLY AVAILABLE PUBLIC-SAFE CORPUS** only:

- `snapshot_v1_20260830_085544.json`
- `folds_snapshot_v1_20260830_085544.json`

## Status

| Artifact | Technical generation | Final methodological validity |
|----------|---------------------|------------------------------|
| Snapshot | PASS | **PROVISIONAL** |
| Folds | PASS | **PROVISIONAL / BLOCKED** |

## Why PROVISIONAL

1. `Annotation/Bahzad Annotations/` is **not present** in this repository
2. Expert holdout narratives (N01, N02, N03, N04, N14) are **placeholders** — not verified
3. Private research workspace may contain additional narratives, expert units, or corrections
4. Folds **must be regenerated** after:
   - Bahzad source sync and audit
   - Validated expert exports created
   - Actual expert holdout determined from authoritative source

## Do NOT use for

- Final experiment reporting
- Model selection
- Hyperparameter tuning
- Thesis results

## Regeneration command (after private data available)

```bash
python My_Project/scripts/generate_snapshot_folds.py
```
