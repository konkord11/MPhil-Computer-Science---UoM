#!/usr/bin/env python3
"""Validate and summarize the pseudonymized narrative annotation corpus.

This is the entry point for working with the ``SABR_v1.2`` annotation files in
``Narratives_Transcriptions_Public_GitHub/``. It loads every
``*.annotated.json`` file, validates the stable top-level structure against a
JSON Schema, and prints (or emits as JSON) a summary of the corpus.

Usage:
    python tools/corpus_report.py                 # human-readable report
    python tools/corpus_report.py --json          # machine-readable JSON
    python tools/corpus_report.py --corpus-dir DIR
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS_DIR = REPO_ROOT / "Narratives_Transcriptions_Public_GitHub"

# Invariants that hold across every file in the corpus. Annotation payloads are
# intentionally heterogeneous (some live at the segment level, some under
# segments[].spans[]), so the schema only pins down the stable skeleton.
NARRATIVE_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["schema_version", "narrative_id", "segments"],
    "properties": {
        "schema_version": {"const": "SABR_v1.2_prototype"},
        "narrative_id": {"type": "string", "minLength": 1},
        "segments": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["segment_id"],
                "properties": {
                    "segment_id": {"type": "string", "minLength": 1},
                    "start_time": {"type": ["number", "null"]},
                    "end_time": {"type": ["number", "null"]},
                    "spans": {"type": "array"},
                },
            },
        },
    },
}


class NarrativeFile:
    """A single loaded and parsed narrative annotation file."""

    def __init__(self, path: Path, data: dict[str, Any]):
        self.path = path
        self.data = data

    @property
    def narrative_id(self) -> str:
        return self.data.get("narrative_id", self.path.stem)

    def segments(self) -> list[dict[str, Any]]:
        segs = self.data.get("segments")
        return segs if isinstance(segs, list) else []

    def annotatable_units(self) -> Iterable[dict[str, Any]]:
        """Yield every annotatable unit (span if present, else the segment)."""
        for seg in self.segments():
            if not isinstance(seg, dict):
                continue
            spans = seg.get("spans")
            if isinstance(spans, list) and spans:
                for span in spans:
                    if isinstance(span, dict):
                        yield span
            else:
                yield seg

    def span_count(self) -> int:
        total = 0
        for seg in self.segments():
            if isinstance(seg, dict) and isinstance(seg.get("spans"), list):
                total += len(seg["spans"])
        return total


def discover_files(corpus_dir: Path) -> list[Path]:
    return sorted(corpus_dir.glob("*/*.annotated.json"))


def load_files(paths: list[Path]) -> tuple[list[NarrativeFile], list[str]]:
    loaded: list[NarrativeFile] = []
    errors: list[str] = []
    for path in paths:
        try:
            with path.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: failed to load JSON ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.name}: top-level JSON is not an object")
            continue
        loaded.append(NarrativeFile(path, data))
    return loaded, errors


def validate_files(files: list[NarrativeFile]) -> list[str]:
    validator = Draft202012Validator(NARRATIVE_SCHEMA)
    errors: list[str] = []
    for nf in files:
        for err in sorted(validator.iter_errors(nf.data), key=str):
            location = "/".join(str(p) for p in err.absolute_path) or "<root>"
            errors.append(f"{nf.path.name} @ {location}: {err.message}")
    return errors


def _top(counter: Counter, limit: int) -> list[tuple[str, int]]:
    return counter.most_common(limit)


def build_summary(files: list[NarrativeFile]) -> dict[str, Any]:
    total_segments = 0
    total_spans = 0
    total_units = 0
    affect_types: Counter = Counter()
    sabr_types: Counter = Counter()
    source_types: Counter = Counter()
    languages: Counter = Counter()
    genders: Counter = Counter()

    for nf in files:
        total_segments += len(nf.segments())
        total_spans += nf.span_count()
        source_meta = nf.data.get("source_meta", {}) or {}
        if isinstance(source_meta, dict):
            if source_meta.get("source_type"):
                source_types[source_meta["source_type"]] += 1
            if source_meta.get("original_language"):
                languages[source_meta["original_language"]] += 1
        profile = nf.data.get("speaker_profile", {}) or {}
        if isinstance(profile, dict) and profile.get("gender"):
            genders[profile["gender"]] += 1

        for unit in nf.annotatable_units():
            total_units += 1
            signals = unit.get("affective_signals")
            if isinstance(signals, dict) and signals.get("affect_type"):
                affect_types[signals["affect_type"]] += 1
            frame = unit.get("sabr_frame")
            if isinstance(frame, dict) and frame.get("sabr_type"):
                sabr_types[frame["sabr_type"]] += 1

    return {
        "narratives": len(files),
        "total_segments": total_segments,
        "total_spans": total_spans,
        "total_annotatable_units": total_units,
        "distinct_affect_types": len(affect_types),
        "distinct_sabr_types": len(sabr_types),
        "source_types": dict(source_types),
        "languages": dict(languages),
        "speaker_genders": dict(genders),
        "top_affect_types": _top(affect_types, 10),
        "top_sabr_types": _top(sabr_types, 10),
    }


def print_report(summary: dict[str, Any]) -> None:
    def header(title: str) -> None:
        print(f"\n{title}")
        print("-" * len(title))

    print("=" * 60)
    print("SABR narrative corpus report")
    print("=" * 60)
    print(f"Narratives loaded:        {summary['narratives']}")
    print(f"Total segments:           {summary['total_segments']}")
    print(f"Total spans:              {summary['total_spans']}")
    print(f"Total annotatable units:  {summary['total_annotatable_units']}")
    print(f"Distinct affect types:    {summary['distinct_affect_types']}")
    print(f"Distinct SABR frames:     {summary['distinct_sabr_types']}")

    header("Source types")
    for name, count in sorted(summary["source_types"].items(), key=lambda kv: -kv[1]):
        print(f"  {count:3d}  {name}")

    header("Languages")
    for name, count in sorted(summary["languages"].items(), key=lambda kv: -kv[1]):
        print(f"  {count:3d}  {name}")

    header("Speaker genders")
    for name, count in sorted(summary["speaker_genders"].items(), key=lambda kv: -kv[1]):
        print(f"  {count:3d}  {name}")

    header("Top affect types")
    for name, count in summary["top_affect_types"]:
        print(f"  {count:3d}  {name}")

    header("Top SABR frame types")
    for name, count in summary["top_sabr_types"]:
        print(f"  {count:3d}  {name}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--corpus-dir",
        type=Path,
        default=DEFAULT_CORPUS_DIR,
        help="Directory containing NarrativeXX_*/ annotation folders.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit the summary as JSON instead of a formatted report.",
    )
    args = parser.parse_args(argv)

    corpus_dir: Path = args.corpus_dir
    if not corpus_dir.is_dir():
        print(f"error: corpus directory not found: {corpus_dir}", file=sys.stderr)
        return 2

    paths = discover_files(corpus_dir)
    if not paths:
        print(f"error: no *.annotated.json files under {corpus_dir}", file=sys.stderr)
        return 2

    files, load_errors = load_files(paths)
    schema_errors = validate_files(files)
    errors = load_errors + schema_errors

    summary = build_summary(files)

    if args.json:
        print(json.dumps({"summary": summary, "errors": errors}, ensure_ascii=False, indent=2))
    else:
        print_report(summary)
        if errors:
            print("\nValidation errors")
            print("-----------------")
            for err in errors:
                print(f"  - {err}")
        else:
            print(f"\nAll {len(files)} files parsed and validated cleanly.")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
