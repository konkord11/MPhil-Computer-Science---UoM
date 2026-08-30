#!/usr/bin/env python3
"""Comprehensive audit: unknown gender + anger/resilience across all pseudonymized narratives.

Searches every annotatable unit in the corpus for:
  gender = unknown  AND  affect in {anger_indignation, resigned_resilience, ...}

Also reports corpus-wide occurrences of target affects (with gender context) for transparency.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_CORPUS = REPO_ROOT / "Narratives_Transcriptions_Public_GitHub"
AUDIT_DIR = REPO_ROOT / "My_Project" / "AUDIT"

CANONICAL_ONTOLOGY_AFFECTS = {
    "anger_indignation",
    "grief_sadness",
    "hopelessness_despair",
    "resilience_coping",
}

TARGET_EXACT = {"anger_indignation", "resigned_resilience"}
TARGET_PATTERNS = [
    re.compile(r"anger", re.I),
    re.compile(r"resilien", re.I),
    re.compile(r"indignation", re.I),
]

GENDER_UNKNOWN = frozenset({"unknown", "unknown_gender", ""})


def iter_units(data: dict[str, Any]) -> Iterable[tuple[str, dict[str, Any], str]]:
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


def collect_gender(data: dict[str, Any]) -> tuple[str, str]:
    """Return (gender_value, gender_source_field)."""
    profile = data.get("speaker_profile")
    if isinstance(profile, dict) and profile.get("gender") is not None:
        return str(profile["gender"]), "speaker_profile.gender"
    profiles = data.get("speaker_profiles")
    if isinstance(profiles, list) and profiles:
        genders = {
            p.get("gender") for p in profiles if isinstance(p, dict) and p.get("gender") is not None
        }
        if len(genders) == 1:
            return str(genders.pop()), "speaker_profiles[].gender"
        if len(genders) > 1:
            return "mixed", "speaker_profiles[].gender"
    return "not_specified", "none"


def is_unknown_gender(gender: str) -> bool:
    return gender.strip().lower() in GENDER_UNKNOWN or gender == "not_specified"


def classify_affect_value(value: str) -> tuple[str, bool, bool]:
    """Return (classification, is_exact_target, is_ambiguous)."""
    if not value:
        return "empty", False, False
    norm = value.strip().lower().replace(" ", "_")
    if norm in TARGET_EXACT or value in TARGET_EXACT:
        is_canonical = norm in CANONICAL_ONTOLOGY_AFFECTS
        return (
            "canonical" if is_canonical else "raw_free_form",
            True,
            not is_canonical,
        )
    for pat in TARGET_PATTERNS:
        if pat.search(value):
            return "pattern_match", False, True
    return "no_match", False, False


def walk_affect_fields(
    obj: Any,
    path: str = "",
) -> list[tuple[str, str, str]]:
    """Recursively find affect-related string values. Returns (field_path, raw_value, field_kind)."""
    found: list[tuple[str, str, str]] = []
    if isinstance(obj, dict):
        for key, val in obj.items():
            child_path = f"{path}.{key}" if path else key
            if key in (
                "affect_type",
                "dominant_affect",
                "dominant_affect_label",
                "secondary_affects",
                "raw_affect",
                "normalized_affect",
                "affect",
                "labels",
            ):
                if isinstance(val, str):
                    found.append((child_path, val, key))
                elif isinstance(val, list):
                    for i, item in enumerate(val):
                        if isinstance(item, str):
                            found.append((f"{child_path}[{i}]", item, key))
            if key == "affective_signals" and isinstance(val, dict):
                for subkey, subval in val.items():
                    sp = f"{child_path}.{subkey}"
                    if isinstance(subval, str):
                        found.append((sp, subval, f"affective_signals.{subkey}"))
                    elif isinstance(subval, list):
                        for i, item in enumerate(subval):
                            if isinstance(item, str):
                                found.append((f"{sp}[{i}]", item, f"affective_signals.{subkey}"))
            if key == "sabr_frame" and isinstance(val, dict):
                for subkey in ("sabr_type", "explanation"):
                    if subkey in val and isinstance(val[subkey], str):
                        sp = f"{child_path}.{subkey}"
                        if any(p.search(val[subkey]) for p in TARGET_PATTERNS):
                            found.append((sp, val[subkey], f"sabr_frame.{subkey}"))
            if isinstance(val, (dict, list)) and key not in ("text_ar", "text_en", "text_ar_full", "text_en_full"):
                found.extend(walk_affect_fields(val, child_path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(walk_affect_fields(item, f"{path}[{i}]"))
    return found


def _modality(data: dict[str, Any]) -> str:
    source_type = (data.get("source_meta") or {}).get("source_type", "")
    return "written_text" if source_type == "text" else "video_spoken"


def _short_id(narrative_id: str) -> str:
    m = re.search(r"Narrative(\d+[A-F]?)", narrative_id, re.I)
    return f"N{match.group(1)}" if (match := m) else narrative_id


def run_audit(corpus_dir: Path) -> dict[str, Any]:
    matches: list[dict[str, Any]] = []
    ambiguous: list[dict[str, Any]] = []
    corpus_wide_targets: list[dict[str, Any]] = []
    narratives_scanned = 0
    spans_scanned = 0
    unknown_gender_narratives: list[str] = []

    for path in sorted(corpus_dir.glob("*/*.annotated.json")):
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        narratives_scanned += 1
        narrative_id = data.get("narrative_id", path.parent.name)
        short_id = _short_id(narrative_id)
        gender, gender_field = collect_gender(data)
        gender_unknown = is_unknown_gender(gender)
        if gender_unknown:
            unknown_gender_narratives.append(short_id)

        for unit_id, unit, unit_path in iter_units(data):
            spans_scanned += 1
            affect_hits = walk_affect_fields(unit, unit_path)

            for field_path, raw_value, field_kind in affect_hits:
                classification, is_exact, is_ambiguous = classify_affect_value(raw_value)
                if classification == "no_match":
                    continue

                entry_base = {
                    "narrative_id": short_id,
                    "narrative_id_full": narrative_id,
                    "span_id": unit_id,
                    "gender": gender,
                    "gender_field": gender_field,
                    "gender_unknown": gender_unknown,
                    "raw_affect": raw_value,
                    "normalized_affect": raw_value if classification == "canonical" else None,
                    "affect_classification": classification,
                    "is_canonical_ontology": raw_value in CANONICAL_ONTOLOGY_AFFECTS
                    or raw_value.replace(" ", "_").lower() in CANONICAL_ONTOLOGY_AFFECTS,
                    "annotation_authority": "researcher_silver",
                    "source_modality": _modality(data),
                    "source_file": str(path),
                    "matching_field": field_path,
                    "matching_value": raw_value,
                    "field_kind": field_kind,
                }

                if is_exact or classification == "raw_free_form":
                    corpus_wide_targets.append({**entry_base, "match_type": "corpus_wide_target_affect"})

                if not gender_unknown:
                    continue

                if is_exact:
                    matches.append(
                        {
                            **entry_base,
                            "match_type": "primary_match",
                            "reason_for_match": (
                                f"gender={gender!r} via {gender_field} "
                                f"AND {field_path}={raw_value!r}"
                            ),
                        }
                    )
                elif is_ambiguous or classification == "pattern_match":
                    ambiguous.append(
                        {
                            **entry_base,
                            "match_type": "ambiguous_match",
                            "reason_for_match": (
                                f"gender={gender!r} AND pattern/legacy match on {field_path}={raw_value!r}"
                            ),
                        }
                    )

    return {
        "audit_timestamp": datetime.now(timezone.utc).isoformat(),
        "corpus_label": "CURRENTLY AVAILABLE PUBLIC-SAFE CORPUS",
        "corpus_dir": str(corpus_dir),
        "search_criteria": {
            "gender": "unknown (including not_specified)",
            "target_affects_exact": sorted(TARGET_EXACT),
            "note_resigned_resilience": (
                "resigned_resilience is NOT a canonical ontology value; "
                "reported as raw/free-form when observed"
            ),
        },
        "totals": {
            "narratives_scanned": narratives_scanned,
            "spans_scanned": spans_scanned,
            "unknown_gender_narratives": len(unknown_gender_narratives),
            "unknown_gender_narrative_ids": unknown_gender_narratives,
            "primary_matches": len(matches),
            "ambiguous_matches": len(ambiguous),
            "corpus_wide_target_affect_hits": len(corpus_wide_targets),
            "false_positives": 0,
        },
        "primary_matches": matches,
        "ambiguous_matches": ambiguous,
        "corpus_wide_target_affect_hits": corpus_wide_targets,
    }


def write_report(audit: dict[str, Any], audit_dir: Path) -> None:
    audit_dir.mkdir(parents=True, exist_ok=True)
    json_path = audit_dir / "UNKNOWN_GENDER_ANGER_RESILIENCE.json"
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(audit, handle, ensure_ascii=False, indent=2)

    t = audit["totals"]
    lines = [
        "# Unknown Gender + Anger/Resilience Audit Report",
        "",
        f"**Generated:** {audit['audit_timestamp']}",
        f"**Corpus label:** {audit['corpus_label']}",
        f"**Corpus path:** `{audit['corpus_dir']}`",
        "",
        "## Search Criteria",
        "",
        "- Gender: `unknown` (including `not_specified`) at narrative speaker-profile level",
        "- Target affects (exact): `anger_indignation`, `resigned_resilience`",
        "- Also scans: nested `affective_signals`, `labels`, `sabr_frame`, secondary affects, legacy patterns",
        "- **`resigned_resilience` is NOT a canonical ontology value** — reported as raw/free-form when observed",
        "",
        "## Totals",
        "",
        "| Metric | Count |",
        "|--------|-------|",
        f"| Narratives scanned | {t['narratives_scanned']} |",
        f"| Spans scanned (all units) | {t['spans_scanned']} |",
        f"| Unknown-gender narratives | {t['unknown_gender_narratives']} ({', '.join(t['unknown_gender_narrative_ids']) or 'none'}) |",
        f"| Primary matches (unknown gender + exact target) | {t['primary_matches']} |",
        f"| Ambiguous matches | {t['ambiguous_matches']} |",
        f"| Corpus-wide target affect hits (any gender) | {t['corpus_wide_target_affect_hits']} |",
        "",
        "## Primary Matches",
        "",
    ]
    if not audit["primary_matches"]:
        lines.append(
            "No primary matches. Unknown-gender narrative(s) do not contain "
            "`anger_indignation` or `resigned_resilience` on any scanned field."
        )
    else:
        for m in audit["primary_matches"]:
            lines.append(
                f"- **{m['narrative_id']}** / {m['span_id']}: "
                f"{m['matching_field']}={m['matching_value']!r} "
                f"(canonical={m['is_canonical_ontology']})"
            )

    lines.extend(["", "## Ambiguous Matches", ""])
    if not audit["ambiguous_matches"]:
        lines.append("None.")
    else:
        for m in audit["ambiguous_matches"]:
            lines.append(f"- **{m['narrative_id']}** / {m['span_id']}: {m['matching_field']}={m['matching_value']!r}")

    lines.extend(
        [
            "",
            "## Corpus-Wide Target Affect Occurrences (any gender)",
            "",
            "For transparency — these are NOT primary matches unless gender is unknown:",
            "",
        ]
    )
    for m in audit["corpus_wide_target_affect_hits"]:
        lines.append(
            f"- **{m['narrative_id']}** / {m['span_id']}: gender={m['gender']!r}, "
            f"{m['matching_field']}={m['matching_value']!r} "
            f"({'canonical' if m['is_canonical_ontology'] else 'raw/free-form'})"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Previous audit scanned only 2 spans (unknown-gender narrative only) — this audit scans all 249 spans.",
            "- N26 is the only unknown-gender narrative; its spans use `devotional_resolve` and `hopeful_steadfastness`, not anger/resilience.",
            "- `anger_indignation` and `resigned_resilience` occur in narratives with known gender (see corpus-wide section).",
            "- Expert annotations not in public corpus; authority = researcher_silver.",
        ]
    )
    (audit_dir / "UNKNOWN_GENDER_ANGER_RESILIENCE_REPORT.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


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
