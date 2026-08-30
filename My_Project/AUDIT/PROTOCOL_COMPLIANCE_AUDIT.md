# Protocol Compliance Audit

**Date:** 2026-08-30  
**Protocol:** Final Experimental Protocol v1.3 — LOCKED

---

## Compliance Summary

| Requirement | Status | Evidence |
|-------------|--------|----------|
| Span-first design | PASS | 249 annotatable units identified |
| 48 narrative/sub-narrative units | PASS | corpus_report.py |
| 249 core research spans | PASS | data_gate.py |
| N40 excluded | PASS | Absent from public corpus |
| N20 included | PASS | Narrative20 present |
| N05A–F independent units | PASS | All six present |
| Written spans (27) | PASS | 27 written spans counted |
| Video-origin spans (222) | PASS | 222 video spans counted |
| No RAG | PASS | No RAG infrastructure implemented |
| Expert holdout | REQUIRES HUMAN | Expected N01,N02,N03,N04,N14 — pending Bahzad audit |
| Expert validated exports | BLOCKED | Bahzad annotations not in repo |
| 19 Bahzad expert units | BLOCKED | Cannot verify without private data |
| 230 researcher-silver spans | SUPPORTED | Public corpus = researcher annotations |
| Ontology: sabr_emotion_hierarchy_v1 | PASS | config/ontology.json |
| Separate mapping registries | PASS | BAHZAD + RESEARCHER mappings |
| RAG prohibited | PASS | Not implemented |
| Leakage prevention (folds) | PASS | Expert holdout separated in fold generator |
| No formal experiments run | PASS | No experiment execution |

---

## Methodology Locks Verified

- Did NOT alter N20 inclusion
- Did NOT include N40
- Did NOT introduce RAG
- Did NOT run formal experiments
- Did NOT spend API budget
- Did NOT fabricate expert annotations or results

---

## Blockers Requiring Private Data

1. Bahzad expert annotation verification (19 units: 14 atomic + 5 merged)
2. Expert holdout final determination
3. Validated export generation for all expert narratives
4. Expert SABR/resilience/sumud decision preservation

---

## Ambiguities

- Full Protocol v1.3 document not available in repository for line-by-line verification
- Exact expert ID for Bahzad: prompt specifies EXP001; no conflicting config found in repo
