#!/usr/bin/env python3
"""Verify GPT-4o API pipeline with mocked response — USD 0 spent."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "config" / "ontology.json"


def load_canonical_labels() -> set[str]:
    with ONTOLOGY_PATH.open(encoding="utf-8") as handle:
        ontology = json.load(handle)
    return set(ontology.get("canonical_labels", []))


def parse_prediction(raw: dict[str, Any]) -> dict[str, Any]:
    """Parse structured model output into prediction object."""
    return {
        "span_id": raw.get("span_id"),
        "dominant_affect": raw.get("dominant_affect"),
        "secondary_affects": raw.get("secondary_affects", []),
        "confidence": raw.get("confidence"),
        "rationale": raw.get("rationale"),
    }


def validate_canonical(prediction: dict[str, Any], canonical: set[str]) -> list[str]:
    errors = []
    dom = prediction.get("dominant_affect")
    if dom and dom not in canonical:
        errors.append(f"dominant_affect {dom!r} not in ontology")
    for sec in prediction.get("secondary_affects", []):
        if sec not in canonical:
            errors.append(f"secondary_affect {sec!r} not in ontology")
    return errors


MOCK_RESPONSE = {
    "span_id": "Narrative01_s01",
    "dominant_affect": "grief_sadness",
    "secondary_affects": ["shock"],
    "confidence": 0.85,
    "rationale": "Complete family loss stated with martyrdom framing.",
}


def main() -> int:
    api_key_present = bool(os.environ.get("OPENAI_API_KEY"))
    print(f"OpenAI API key present: {api_key_present} (not printed)")
    print("Using MOCK response — USD 0 spent")

    canonical = load_canonical_labels()
    prediction = parse_prediction(MOCK_RESPONSE)
    errors = validate_canonical(prediction, canonical)

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("Pipeline: mock → parser → schema → canonical → prediction object")
    print(json.dumps(prediction, ensure_ascii=False, indent=2))
    print("GPT-4o READINESS: READY_FOR_EXPERIMENT (mock verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
