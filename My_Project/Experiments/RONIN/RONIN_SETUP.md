# RONIN Setup Guide

**Protocol:** v1.3 — Preparation phase

---

## Prerequisites

1. RONIN account with GPU allocation
2. Hugging Face token (for model downloads)
3. Project data synced to RONIN filesystem

---

## Setup Steps (DO NOT RUN FULL JOBS YET)

```bash
# 1. Load modules (adjust to actual RONIN config)
module load python/3.12
module load cuda/12.x

# 2. Create virtual environment
python3 -m venv ~/sabr-venv
source ~/sabr-venv/bin/activate
pip install -r requirements.txt
pip install torch transformers peft accelerate datasets

# 3. Verify GPU
python -c "import torch; print(torch.cuda.is_available())"

# 4. Technical smoke test (single model, non-research input)
python My_Project/scripts/model_smoke_test.py --model aubmindlab/bert-base-arabertv02
```

---

## Data Paths on RONIN

| Path | Content |
|------|---------|
| `$PROJECT/Data/experiment_ready/snapshots/` | Frozen snapshots |
| `$PROJECT/Data/experiment_ready/folds/` | Grouped folds |
| `$PROJECT/Data/validated_expert/` | Expert validated exports |

---

## Job Submission

Use templates in `JOB_TEMPLATES/` — do NOT submit until human authorization.
