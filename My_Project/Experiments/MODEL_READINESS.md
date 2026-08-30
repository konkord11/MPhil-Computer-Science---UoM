# Model Readiness Table

**Date:** 2026-08-30  
**Status:** Preparation — technical smoke tests not run (GPU/API not available in this VM)

| model | exact_checkpoint | tokenizer | parameter_count | dependencies | VRAM_requirement | device | RONIN_compatibility | inference_compatibility | training_compatibility | PEFT_compatibility | status | test_date |
|-------|------------------|-----------|-----------------|--------------|------------------|--------|---------------------|-------------------------|------------------------|--------------------|--------|-----------|
| AraBERT | aubmindlab/bert-base-arabertv02 | AutoTokenizer | ~110M | transformers, torch | ~2GB | GPU | UNKNOWN | UNKNOWN | UNKNOWN | N/A (encoder) | NOT_TESTED | — |
| MARBERTv2 | UBC-NLP/MARBERTv2 | AutoTokenizer | ~110M | transformers, torch | ~2GB | GPU | UNKNOWN | UNKNOWN | UNKNOWN | N/A (encoder) | NOT_TESTED | — |
| CAMeLBERT | CAMeL-Lab/bert-base-arabic-camelbert-msa | AutoTokenizer | ~110M | transformers, torch | ~2GB | GPU | UNKNOWN | UNKNOWN | UNKNOWN | N/A (encoder) | NOT_TESTED | — |
| EmotionRoBERTa | j-hartmann/emotion-english-roberta-large | AutoTokenizer | ~355M | transformers, torch | ~4GB | GPU | UNKNOWN | UNKNOWN | UNKNOWN | N/A (encoder) | NOT_TESTED | — |
| Jais | core42/jais-13b | AutoTokenizer | ~13B | transformers, torch, accelerate | ~26GB+ | GPU | UNKNOWN | UNKNOWN | UNKNOWN | LoRA/DoRA candidate | NOT_TESTED | — |
| Qwen | Qwen/Qwen2.5-7B-Instruct | AutoTokenizer | ~7B | transformers, torch, accelerate | ~14GB+ | GPU | UNKNOWN | UNKNOWN | UNKNOWN | LoRA/DoRA candidate | NOT_TESTED | — |
| GPT-4o | gpt-4o | tiktoken | — | openai SDK | API | Cloud | N/A | READY (mock tested) | N/A | N/A | READY_FOR_EXPERIMENT | 2026-08-30 |
| LoRA | PEFT adapter on generative base | — | adapter | peft, transformers | +adapter | GPU | UNKNOWN | UNKNOWN | UNKNOWN | Method not model | NOT_TESTED | — |
| DoRA | PEFT adapter on generative base | — | adapter | peft, transformers | +adapter | GPU | UNKNOWN | UNKNOWN | UNKNOWN | Method not model | NOT_TESTED | — |

---

## Notes

- Exact checkpoint IDs must be confirmed against Protocol v1.3 before experiments
- LoRA and DoRA are adaptation methods, not independent foundation models
- RONIN GPU environment not accessible from this cloud VM — see RONIN_ENVIRONMENT.md
- GPT-4o pipeline verified with mocked response (USD 0 spent)
