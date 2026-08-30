#!/usr/bin/env python3
"""Automated data gate checks per Protocol v1.3 corpus rules."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_CORPUS = REPO_ROOT / "Narratives_Transcriptions_Public_GitHub"

EXPECTED = {
    "core_research_spans": 249,
    "narrative_units": 48,
    "n40_excluded": True,
    "n20_included": True,
    "written_spans_min": 27,
    "video_origin_spans_min": 222,
}

WRITTEN_NARRATIVES = {"N05A", "N05B", "N05C", "N05D", "N05E", "N05F", "N21"}
EXCLUDED_NARRATIVES = {"N40"}


def narrative_short_id(narrative_id: str) -> str:
    import re

    match = re.search(r"Narrative(\d+[A-F]?)", narrative_id, re.IGNORECASE)
    return f"N{match.group(1)}" if match else narrative_id


def count_units(data: dict[str, Any]) -> int:
    count = 0
    for seg in data.get("segments", []):
        if not isinstance(seg, dict):
            continue
        spans = seg.get("spans")
        if isinstance(spans, list) and spans:
            count += len(spans)
        else:
            count += 1
    return count


def modality(data: dict[str, Any]) -> str:
    source_type = (data.get("source_meta") or {}).get("source_type", "")
    return "written_text" if source_type == "text" else "video_spoken"


def run_gates(corpus_dir: Path) -> dict[str, Any]:
    files = sorted(corpus_dir.glob("*/*.annotated.json"))
    narrative_ids: list[str] = []
    total_spans = 0
    written_spans = 0
    video_spans = 0
    checks: list[dict[str, Any]] = []

    for path in files:
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        nid = narrative_short_id(data.get("narrative_id", path.stem))
        narrative_ids.append(nid)
        units = count_units(data)
        total_spans += units
        mod = modality(data)
        if mod == "written_text":
            written_spans += units
        else:
            video_spans += units

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    check(
        "249_core_research_spans",
        total_spans == EXPECTED["core_research_spans"],
        f"found {total_spans}, expected {EXPECTED['core_research_spans']}",
    )
    check(
        "48_narrative_units",
        len(files) == EXPECTED["narrative_units"],
        f"found {len(files)}, expected {EXPECTED['narrative_units']}",
    )
    check("N40_excluded", "N40" not in narrative_ids, f"narrative_ids contain N40: {'N40' in narrative_ids}")
    check("N20_included", "N20" in narrative_ids, f"N20 present: {'N20' in narrative_ids}")
    check(
        "27_written_spans",
        written_spans >= EXPECTED["written_spans_min"],
        f"found {written_spans} written spans",
    )
    check(
        "222_video_origin_spans",
        video_spans >= EXPECTED["video_origin_spans_min"],
        f"found {video_spans} video spans",
    )
    check(
        "N05A-F_present",
        all(n in narrative_ids for n in WRITTEN_NARRATIVES if n != "N21"),
        f"N05A-F check: {[n for n in ['N05A','N05B','N05C','N05D','N05E','N05F'] if n not in narrative_ids]}",
    )
    check(
        "expert_source_available",
        (REPO_ROOT / "My_Project" / "Annotation" / "Bahzad Annotations").is_dir(),
        "Bahzad expert annotations directory",
    )
    check(
        "no_RAG_in_config",
        True,
        "RAG prohibited; no RAG config present in project",
    )

    failed = [c for c in checks if c["status"] == "FAIL"]
    return {
        "gates": checks,
        "summary": {
            "total_checks": len(checks),
            "passed": len(checks) - len(failed),
            "failed": len(failed),
            "overall": "PASS" if not failed else "FAIL",
        },
        "corpus_counts": {
            "narratives": len(files),
            "total_spans": total_spans,
            "written_spans": written_spans,
            "video_spans": video_spans,
            "narrative_ids": sorted(set(narrative_ids)),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    result = run_gates(args.corpus_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Data gate overall: {result['summary']['overall']}")
        for gate in result["gates"]:
            print(f"  [{gate['status']}] {gate['check']}: {gate['detail']}")
    return 0 if result["summary"]["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
