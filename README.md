# MPhil-Computer-Science---UoM

NLP research for MPhil Computer Science at UoM.

This repository holds a pseudonymized narrative annotation corpus
(`SABR_v1.2` schema) under `Narratives_Transcriptions_Public_GitHub/`. Each
`NarrativeXX_Pseudonymized/NarrativeXX_Pseudonymized.annotated.json` file
contains Arabic/English transcriptions segmented into annotatable units with
event frames, affective signals, contextual markers, and SABR frames.

## Development environment

The tooling targets Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

(Cloud Agents provision this automatically via `.cursor/environment.json`.)

## Corpus report tool

`tools/corpus_report.py` loads every annotation file, validates the stable
top-level structure against a JSON Schema, and prints a summary of the corpus:

```bash
python tools/corpus_report.py            # human-readable report
python tools/corpus_report.py --json     # machine-readable JSON
```

It exits non-zero if any file fails to parse or violates the schema, so it can
double as a lightweight CI/data-integrity check.
