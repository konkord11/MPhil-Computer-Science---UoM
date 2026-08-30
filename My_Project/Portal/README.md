# Portal Status

**Date:** 2026-08-30 (corrected)

---

## Canonical Portal

Expected location per project specification:

```text
Annotation/sabr-annotation-portal/
```

**Status: NOT PRESENT in current GitHub repository.**

No competing canonical portal was found in this repo. The private research workspace may contain the canonical portal when synced.

---

## Local Preparation Utility

```text
My_Project/Portal/app.py
```

**Classification: LOCAL PREPARATION UTILITY**

This Flask app is **not** the canonical annotation portal. It exists to:

1. Exercise the validated-export pipeline during preparation
2. Provide individual + ZIP download endpoints for testing
3. Demonstrate status UI (Pseudonymized Source / Researcher Annotated / EXP001 — Validated)

When `Annotation/sabr-annotation-portal/` becomes available:

- **Integrate** validated-export functionality into the canonical portal
- **Do not** maintain two portals with divergent data logic
- Retire or clearly subordinate this utility

---

## Required Functionality (to integrate into canonical portal when available)

| Feature | Local utility | Canonical portal |
|---------|---------------|------------------|
| Individual validated download | Implemented | BLOCKED (no expert data) |
| Download All Validated ZIP | Implemented | BLOCKED (no expert data) |
| Status visibility | Implemented | BLOCKED (no expert data) |
| Expert correction merge | Via `validated_export.py` | Shared module |

---

## Shared Export Module

The export logic lives in:

```text
My_Project/scripts/validated_export.py
```

Both portals should call this module — not duplicate merge logic.
