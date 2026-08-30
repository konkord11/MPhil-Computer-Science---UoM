# Experiment Registry

**Protocol:** v1.3  
**Status:** All experiments READY_FOR_AUTHORIZATION

| experiment_id | research_question | model | condition | dataset | status |
|---------------|-------------------|-------|-----------|---------|--------|
| E0-AraBERT | Encoder baseline | AraBERT | zero-shot | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E0-MARBERT | Encoder baseline | MARBERTv2 | zero-shot | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E0-CAMeLBERT | Encoder baseline | CAMeLBERT | zero-shot | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E0-EmotionRoBERTa | Encoder baseline | EmotionRoBERTa | zero-shot | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E1-Generic | Generic generative baseline | Qwen/Jais | generic prompt | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E2-Cultural | Cultural calibration | Qwen/Jais | cultural prompt | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E3-Lexicon | Lexicon adaptation | Qwen/Jais | lexicon prompt | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E4-FewShot | Few-shot adaptation | Qwen/Jais | training-fold examples | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E5-LoRA | PEFT LoRA | Qwen/Jais + LoRA | fine-tuned adapter | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E6-DoRA | PEFT DoRA | Qwen/Jais + DoRA | fine-tuned adapter | snapshot_v1 / folds | READY_FOR_AUTHORIZATION |
| E-GPT4o | API generative | GPT-4o | cultural + structured output | snapshot_v1 / expert holdout | READY_FOR_AUTHORIZATION |

---

## Common Dependencies

- Dataset snapshot: `My_Project/Data/experiment_ready/snapshots/snapshot_v1_*.json`
- Folds: `My_Project/Data/experiment_ready/folds/folds_*.json`
- Ontology: `sabr_emotion_hierarchy_v1`
- Seed: 42
- Expert holdout: N01, N02, N03, N04, N14 (pending Bahzad audit)
- N40: excluded
- RAG: prohibited

---

## Authorization

Execute only after explicit human command, e.g. `AUTHORIZE EXPERIMENT E0-AraBERT`
