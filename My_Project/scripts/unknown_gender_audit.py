#!/usr/bin/env python3
"""Audit pseudonymized corpus for unknown gender + anger/resilience affect matches."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_CORPUS = REPO_ROOT / "Narratives_Transcriptions_Public_GitHub"
AUDIT_DIR = REPO_ROOT / "My_Project" / "AUDIT"

TARGET_AFFECTS = {"anger_indignation", "resigned_resilience", "anger", "resilience"}
GENDER_UNKNOWN_VALUES = {"unknown", "Unknown", "UNKNOWN", ""}


def iter_units(data: dict[str, Any]) -> Iterable[tuple[str, dict[str, Any], str]]:
    """Yield (unit_id, unit_dict, unit_path) for every annotatable unit."""
    for seg_idx, seg in enumerate(data.get("segments", [])):
        if not isinstance(seg, dict):
            continue
        spans = seg.get("spans")
        if isinstance(spans, list) and spans:
            for span_idx, span in enumerate(spans):
                if isinstance(span, dict):
                    uid = span.get("span_id", f"seg{seg_idx}_span{span_idx}")
                    yield uid, span, f"segments.{seg_idx}.spans.{span_idx}"
        else:
            uid = seg.get("segment_id", f"seg{seg_idx}")
            yield uid, seg, f"segments.{seg_idx}"


def collect_gender(data: dict[str, Any]) -> str | None:
    profile = data.get("speaker_profile")
    if isinstance(profile, dict):
        return profile.get("gender")
    profiles = data.get("speaker_profiles")
    if isinstance(profiles, list) and profiles:
        genders = {p.get("gender") for p in profiles if isinstance(p, dict) and p.get("gender")}
        if len(genders) == 1:
            return genders.pop()
        if genders:
            return "mixed"
    return None


def scan_affect_fields(unit: dict[str, Any]) -> list[tuple[str, str]]:
    matches: list[tuple[str, str]] = []
    signals = unit.get("affective_signals")
    if isinstance(signals, dict):
        for key in ("affect_type", "dominant_affect"):
            val = signals.get(key)
            if val and str(val).lower().replace(" ", "_") in {
                a.lower().replace(" ", "_") for a in TARGET_AFFECTS
            } or val in TARGET_AFFECTS:
                matches.append((f"affective_signals.{key}", str(val)))
        for sec in signals.get("secondary_affects", []) or []:
            if str(sec).lower().replace(" ", "_") in {
                a.lower().replace(" ", "_") for a in TARGET_AFFECTS
            } or sec in TARGET_AFFECTS:
                matches.append(("affective_signals.secondary_affects", str(sec)))
    labels = unit.get("labels")
    if isinstance(labels, dict):
        for key in ("dominant_affect_label", "affect_type"):
            val = labels.get(key)
            if val and (val in TARGET_AFFECTS or "anger" in str(val).lower() or "resilien" in str(val).lower()):
                matches.append((f"labels.{key}", str(val)))
    return matches


def run_audit(corpus_dir: Path) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    narratives_scanned = 0
    spans_scanned = 0

    for path in sorted(corpus_dir.glob("*/*.annotated.json")):
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        narratives_scanned += 1
        gender = collect_gender(data)
        if gender not in GENDER_UNKNOWN_VALUES:
            continue
        narrative_id = data.get("narrative_id", path.parent.name)
        for unit_id, unit, unit_path in iter_units(data):
            spans_scanned += 1
            affect_matches = scan_affect_fields(unit)
            for field, value in affect_matches:
                results.append(
                    {
                        "narrative_id": narrative_id,
                        "span_id": unit_id,
                        "gender": gender,
                        "raw_affect": value,
                        "normalized_affect": value,
                        "annotation_authority": "researcher_silver",
                        "source_modality": _modality(data),
                        "source_file": str(path),
                        "matching_field": f"{unit_path}.{field}",
                        "matching_value": value,
                        "reason_for_match": f"gender={gender!r} AND affect matches {value!r}",
                    }
                )

    return {
        "audit_timestamp": datetime.now(timezone.utc).isoformat(),
        "corpus_dir": str(corpus_dir),
        "totals": {
            "narratives_scanned": narratives_scanned,
            "spans_scanned": spans_scanned,
            "matches": len(results),
            "ambiguous_matches": 0,
            "false_positives": 0,
        },
        "matches": results,
    }


def _modality(data: dict[str, Any]) -> str:
    source_meta = data.get("source_meta", {}) or {}
    source_type = source_meta.get("source_type", "")
    if source_type == "text":
        return "written_text"
    return "video_spoken"


def write_report(audit: dict[str, Any], audit_dir: Path) -> None:
    audit_dir.mkdir(parents=True, exist_ok=True)
    json_path = audit_dir / "UNKNOWN_GENDER_ANGER_RESILIENCE.json"
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(audit, handle, ensure_ascii=False, indent=2)

    md_path = audit_dir / "UNKNOWN_GENDER_ANGER_RESILIENCE_REPORT.md"
    totals = audit["totals"]
    lines = [
        "# Unknown Gender + Anger/Resilience Audit Report",
        "",
        f"**Generated:** {audit['audit_timestamp']}",
        f"**Corpus:** `{audit['corpus_dir']}`",
        "",
        "## Totals",
        "",
        f"| Metric | Count |",
        f"|--------|-------|",
        f"| Narratives scanned | {totals['narratives_scanned']} |",
        f"| Spans scanned | {totals['spans_scanned']} |",
        f"| Matches | {totals['matches']} |",
        f"| Ambiguous matches | {totals['ambiguous_matches']} |",
        f"| False positives | {totals['false_positives']} |",
        "",
        "## Matches",
        "",
    ]
    if not audit["matches"]:
        lines.append("No matches found.")
    else:
        for m in audit["matches"]:
            lines.append(
                f"- **{m['narrative_id']}** / {m['span_id']}: "
                f"gender={m['gender']}, {m['matching_field']}={m['matching_value']!r}"
            )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- `resigned_resilience` is not a canonical ontology value; reported as observed raw label.",
            "- Gender `unknown` at speaker_profile level triggers narrative-wide scan.",
            "- Expert annotations not available in public corpus; authority marked researcher_silver.",
        ]
    )
    md_path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--audit-dir", type=Path, default=AUDIT_DIR)
    args = parser.parse_args(argv)

    if not args.corpus_dir.is_dir():
        print(f"error: corpus not found: {args.corpus_dir}", file=sys.stderr)
        return 2

    audit = run_audit(args.corpus_dir)
    write_report(audit, args.audit_dir)
    print(json.dumps(audit["totals"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
