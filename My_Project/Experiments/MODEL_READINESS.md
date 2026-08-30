# Model Readiness Matrix

**Date:** 2026-08-30 (corrected)  
**Policy:** No research inference. Import/checkpoint smoke tests only where environment permits.

**Status legend:** PASS | READY | PROVISIONAL | BLOCKED | NOT_TESTED | REQUIRES_HUMAN

---

## Encoder / Arabic Models

| Field | AraBERT | MARBERTv2 | CAMeLBERT | EmotionRoBERTa |
|-------|---------|-----------|-----------|----------------|
| **exact checkpoint** | `aubmindlab/bert-base-arabertv02` — CHECKPOINT REQUIRES CONFIRMATION against Protocol v1.3 | `UBC-NLP/MARBERTv2` — CHECKPOINT REQUIRES CONFIRMATION | `CAMeL-Lab/bert-base-arabic-camelbert-msa` — CHECKPOINT REQUIRES CONFIRMATION | `j-hartmann/emotion-english-roberta-large` — CHECKPOINT REQUIRES CONFIRMATION (English-trained; dialect limitation) |
| **tokenizer** | AutoTokenizer (same checkpoint) | AutoTokenizer | AutoTokenizer | AutoTokenizer |
| **model architecture** | BERT encoder | BERT encoder (dialect-aware pretrain) | BERT encoder (MSA) | RoBERTa encoder |
| **required packages** | torch, transformers | torch, transformers | torch, transformers | torch, transformers |
| **Python compatibility** | 3.10+ (tested 3.12 in venv) | 3.10+ | 3.10+ | 3.10+ |
| **PyTorch compatibility** | NOT_TESTED (torch not installed in prep venv) | NOT_TESTED | NOT_TESTED | NOT_TESTED |
| **CUDA requirement** | Recommended for inference | Recommended | Recommended | Recommended |
| **estimated VRAM** | ~2 GB inference | ~2 GB | ~2 GB | ~4 GB |
| **RONIN compatibility** | BLOCKED (no RONIN access) | BLOCKED | BLOCKED | BLOCKED |
| **local compatibility (this VM)** | NOT_TESTED (no GPU smoke) | NOT_TESTED | NOT_TESTED | NOT_TESTED |
| **inference readiness** | PROVISIONAL (checkpoint unconfirmed) | PROVISIONAL | PROVISIONAL | PROVISIONAL |
| **training readiness** | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED |
| **PEFT readiness** | N/A (encoder baseline) | N/A | N/A | N/A |
| **download status** | NOT_DOWNLOADED | NOT_DOWNLOADED | NOT_DOWNLOADED | NOT_DOWNLOADED |
| **smoke-test status** | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED |
| **blocker** | RONIN access; checkpoint confirmation; no GPU in cloud VM | Same | Same | English pretrain — REQUIRES_HUMAN for Arabic applicability |

---

## Generative Models

| Field | Jais | Qwen | GPT-4o |
|-------|------|------|--------|
| **exact checkpoint** | `core42/jais-13b` — CHECKPOINT REQUIRES CONFIRMATION | `Qwen/Qwen2.5-7B-Instruct` — CHECKPOINT REQUIRES CONFIRMATION | `gpt-4o` (API model ID) — CHECKPOINT REQUIRES CONFIRMATION |
| **tokenizer** | AutoTokenizer | AutoTokenizer | tiktoken / OpenAI tokenizer |
| **model architecture** | Arabic-capable causal LM (~13B) | Causal LM instruct (~7B) | API-hosted generative |
| **required packages** | torch, transformers, accelerate | torch, transformers, accelerate | openai SDK |
| **Python compatibility** | 3.10+ | 3.10+ | 3.10+ |
| **PyTorch compatibility** | NOT_TESTED | NOT_TESTED | N/A (API) |
| **CUDA requirement** | ~26 GB+ VRAM | ~14 GB+ VRAM | None (cloud API) |
| **estimated VRAM** | ~26 GB (fp16) | ~14 GB (fp16) | API-billed |
| **RONIN compatibility** | BLOCKED | BLOCKED | N/A |
| **local compatibility** | NOT_TESTED | NOT_TESTED | PROVISIONAL (mock pipeline PASS) |
| **inference readiness** | PROVISIONAL | PROVISIONAL | READY (mock only; no paid calls) |
| **training readiness** | NOT_TESTED | NOT_TESTED | N/A |
| **PEFT readiness** | PROVISIONAL (LoRA/DoRA candidate) | PROVISIONAL | N/A |
| **download status** | NOT_DOWNLOADED | NOT_DOWNLOADED | API (no local download) |
| **smoke-test status** | NOT_TESTED | NOT_TESTED | PASS (mock parser/schema, USD 0) |
| **blocker** | RONIN GPU; checkpoint confirmation; VRAM | Same | Budget authorization for research calls |

---

## PEFT Methods (not independent models)

| Field | LoRA | DoRA |
|-------|------|------|
| **exact checkpoint** | Adapter on generative base — base CHECKPOINT REQUIRES CONFIRMATION | Adapter on generative base — base CHECKPOINT REQUIRES CONFIRMATION |
| **tokenizer** | Inherits from base model | Inherits from base model |
| **model architecture** | Low-rank adapter layers | Weight-decomposed adapter |
| **required packages** | peft, torch, transformers | peft, torch, transformers |
| **Python compatibility** | 3.10+ | 3.10+ |
| **PyTorch compatibility** | NOT_TESTED | NOT_TESTED |
| **CUDA requirement** | Base model VRAM + adapter overhead | Base model VRAM + adapter overhead |
| **estimated VRAM** | Base + ~1–2 GB adapter overhead | Base + ~1–2 GB adapter overhead |
| **RONIN compatibility** | BLOCKED | BLOCKED |
| **local compatibility** | NOT_TESTED | NOT_TESTED |
| **inference readiness** | PROVISIONAL | PROVISIONAL |
| **training readiness** | NOT_TESTED (synthetic test not run) | NOT_TESTED |
| **PEFT readiness** | PROVISIONAL (package not installed in prep venv) | PROVISIONAL |
| **download status** | NOT_DOWNLOADED | NOT_DOWNLOADED |
| **smoke-test status** | NOT_TESTED | NOT_TESTED |
| **blocker** | RONIN GPU; base model selection REQUIRES_HUMAN; no training on real corpus until authorized |

---

## Import Smoke Test (this VM)

Run: `python My_Project/scripts/import_smoke_test.py`

Core prep packages (jsonschema, flask, docx, pytest): expected PASS  
ML packages (torch, transformers, peft): NOT_INSTALLED in current prep venv — NOT_TESTED

---

## Summary

| Category | Status |
|----------|--------|
| Checkpoint IDs confirmed | REQUIRES_HUMAN / Protocol v1.3 |
| GPU smoke tests | NOT_TESTED (no RONIN, no local GPU) |
| GPT-4o mock pipeline | PASS |
| Research inference | NOT STARTED (by design) |
| API spend | USD 0 |
