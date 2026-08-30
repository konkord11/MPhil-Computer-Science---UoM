# Data Version Audit

**Date:** 2026-08-30

---

## Data Tiers

| Tier | Location | Status |
|------|----------|--------|
| A. Original/private | Not in GitHub repo | NOT ACCESSIBLE |
| B. Pseudonymized (research) | Referenced as internal; public subset in repo | PARTIAL |
| C. Public-safe | `Narratives_Transcriptions_Public_GitHub/` | PRESENT |

---

## Public Corpus Version

| Field | Value |
|-------|-------|
| Files | 48 `*.annotated.json` |
| Schema | SABR_v1.2_prototype |
| Export mode | annotations_only |
| Reversibility metadata | Stripped (per README.txt) |
| Last git commit touching corpus | Publish pseudonymized Narrative 20 |

---

## Counts Verified

| Metric | Expected | Actual | Match |
|--------|----------|--------|-------|
| Core spans | 249 | 249 | YES |
| Narratives | 48 | 48 | YES |
| Written spans | 27 | 27 | YES |
| Video spans | 222 | 222 | YES |
| N40 | excluded | absent | YES |
| N20 | included | present | YES |

---

## Expert Data

| Source | Status |
|--------|--------|
| Bahzad Annotations | **MISSING from repo** |
| Validated exports | **BLOCKED** — pipeline ready, no source data |
| Expert holdout | Expected N01,N02,N03,N04,N14 — unverified |

---

## Snapshot Generated

- `My_Project/Data/experiment_ready/snapshots/snapshot_v1_20260830_*.json`
- Folds: `My_Project/Data/experiment_ready/folds/folds_snapshot_v1_*.json`
