# RONIN Environment

**Date:** 2026-08-30  
**Status:** BLOCKED — RONIN university GPU cluster not accessible from this cloud VM

---

## Expected Documentation (when RONIN accessible)

| Item | Value |
|------|-------|
| GPU type | [To be documented on RONIN login] |
| GPU count | [To be documented] |
| VRAM | [To be documented] |
| CUDA | [To be documented] |
| Python | 3.12+ recommended |
| PyTorch | [To be documented] |
| Transformers | [To be documented] |
| PEFT | Required for LoRA/DoRA |
| Partitions | [To be documented] |
| Wall-time limits | [To be documented] |

---

## Action Required

1. SSH to RONIN and run environment inspection script
2. Document actual module/container configuration
3. Run technical smoke tests on one encoder model
4. Verify PEFT compatibility with selected generative base

See `RONIN_SETUP.md` for setup steps and `JOB_TEMPLATES/` for prepared Slurm templates.
