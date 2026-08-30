# Project Structure Audit

**Date:** 2026-08-30  
**Auditor:** Cloud Agent (preparation phase)  
**Protocol:** Final Experimental Protocol v1.3 — LOCKED (referenced; document not in repo)

---

## Repository Overview

| Component | Expected Location | Status |
|-----------|-------------------|--------|
| Public pseudonymized corpus | `Narratives_Transcriptions_Public_GitHub/` | **PRESENT** — 48 narratives |
| Private My_Project workspace | `My_Project/` | **CREATED** (this session) |
| Bahzad expert annotations | `My_Project/Annotation/Bahzad Annotations/` | **MISSING** |
| Original/private narratives | Internal research_private | **NOT IN REPO** |
| Annotation portal | `My_Project/Portal/` | **CREATED** |
| Protocol v1.3 document | — | **NOT IN REPO** |
| Experiment code | `My_Project/Experiments/` | **CREATED** (scaffolding) |
| Thesis materials | `My_Project/Thesis/` | **CREATED** (scaffolding) |

---

## Public Corpus Structure

```
Narratives_Transcriptions_Public_GitHub/
├── Narrative01_Pseudonymized/
│   └── Narrative01_Pseudonymized.annotated.json
├── ...
├── Narrative44_Pseudonymized/
│   └── Narrative44_Pseudonymized.annotated.json
└── README.txt
```

- **48 narrative folders** (N01–N04, N05A–F, N06–N39, N41–N44)
- **N40 excluded** from public bundle (confirmed absent)
- **N20 included** (present)
- Schema: `SABR_v1.2_prototype`
- Export mode: `annotations_only` (GitHub-safe)

---

## Created My_Project Structure

```
My_Project/
├── AUDIT/                    # Audit reports and work state
├── Annotation/               # Placeholder for Bahzad (awaiting private sync)
├── config/                   # Ontology and mappings
├── Data/
│   ├── experiment_ready/     # Snapshots, folds, manifests
│   └── validated_expert/     # Validated exports (awaiting expert data)
├── Experiments/              # Model/RONIN/budget readiness
├── Portal/                   # Flask annotation portal
├── scripts/                  # Export, audit, data gate scripts
├── schemas/                  # JSON schemas
├── tests/                    # Deterministic tests
└── Thesis/                   # Thesis chapter scaffolding
```

---

## Key Findings

1. GitHub repo contains **public-safe subset only**; private workspace referenced in README.txt
2. No expert validation layer in public corpus files
3. `tools/corpus_report.py` provides baseline validation (48 files, 249 units — PASS)
4. Preparation infrastructure created to receive private data when synced

---

## Recommendations

1. Sync private workspace including `Annotation/Bahzad Annotations/`
2. Mount Protocol v1.3 document to `My_Project/docs/`
3. Run validated export after expert data available
4. Re-run data gate — expect PASS after expert source present
