# RONIN Model Readiness

**Date:** 2026-08-30 (corrected)

| Component | Status |
|-----------|--------|
| Slurm job templates | READY (templates only — not submitted) |
| RONIN environment documentation | BLOCKED (no cluster access from this VM) |
| GPU smoke tests | NOT_TESTED |
| Research job submission | NOT_ALLOWED (preparation phase) |
| Encoder inference on RONIN | BLOCKED |
| Generative inference on RONIN | BLOCKED |
| LoRA training on RONIN | BLOCKED |
| DoRA training on RONIN | BLOCKED |

---

## What template creation proves

- Reproducible job structure exists
- Resource request placeholders are defined

## What template creation does NOT prove

- Actual partition names, modules, or wall-time limits on RONIN
- GPU type, VRAM, or CUDA version on RONIN
- Model load success on RONIN hardware
- Hugging Face download access from RONIN nodes

---

## Required actions when RONIN becomes available

1. SSH login and document actual environment → `RONIN_ENVIRONMENT.md`
2. Run `import_smoke_test.py` and `model_smoke_test.py` on one encoder
3. Confirm checkpoint IDs against Protocol v1.3
4. Update this file with NOT_TESTED → PASS/FAIL per model

**Do not submit research jobs until human authorization.**
