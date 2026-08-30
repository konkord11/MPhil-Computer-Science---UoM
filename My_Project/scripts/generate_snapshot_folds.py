#!/usr/bin/env python3
"""Generate experiment snapshot and grouped folds from validated corpus."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_CORPUS = REPO_ROOT / "Narratives_Transcriptions_Public_GitHub"
SNAPSHOT_DIR = REPO_ROOT / "My_Project" / "Data" / "experiment_ready" / "snapshots"
FOLD_DIR = REPO_ROOT / "My_Project" / "Data" / "experiment_ready" / "folds"
MANIFEST_DIR = REPO_ROOT / "My_Project" / "Data" / "experiment_ready" / "manifests"

EXCLUDED = {"N40"}
# PROVISIONAL ONLY — must be verified from Annotation/Bahzad Annotations/ when available
EXPERT_HOLDOUT_PROVISIONAL = {"N01", "N02", "N03", "N04", "N14"}
N05_FAMILY = {"N05A", "N05B", "N05C", "N05D", "N05E", "N05F"}
FOLD_SEED = 42
N_FOLDS = 5


def narrative_short_id(narrative_id: str) -> str:
    import re

    match = re.search(r"Narrative(\d+[A-F]?)", narrative_id, re.IGNORECASE)
    return f"N{match.group(1)}" if match else narrative_id


def load_corpus(corpus_dir: Path) -> list[dict[str, Any]]:
    records = []
    for path in sorted(corpus_dir.glob("*/*.annotated.json")):
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        nid = narrative_short_id(data.get("narrative_id", path.stem))
        if nid in EXCLUDED:
            continue
        spans = []
        for seg in data.get("segments", []):
            spans_list = seg.get("spans")
            if isinstance(spans_list, list) and spans_list:
                for span in spans_list:
                    spans.append(
                        {
                            "span_id": span.get("span_id"),
                            "narrative_id": nid,
                        }
                    )
            else:
                spans.append(
                    {
                        "span_id": seg.get("segment_id"),
                        "narrative_id": nid,
                    }
                )
        records.append({"narrative_id": nid, "spans": spans, "source_file": str(path)})
    return records


def grouping_key(narrative_id: str) -> str:
    if narrative_id in N05_FAMILY:
        return "N05_family"
    return narrative_id


def create_snapshot(corpus: list[dict[str, Any]], expert_holdout: set[str]) -> dict[str, Any]:
    all_spans = [s for rec in corpus for s in rec["spans"]]
    narrative_ids = sorted({rec["narrative_id"] for rec in corpus})
    snapshot_id = f"snapshot_v1_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"

    written_nids = {"N05A", "N05B", "N05C", "N05D", "N05E", "N05F", "N21"}
    written_spans = sum(
        len(rec["spans"]) for rec in corpus if rec["narrative_id"] in written_nids
    )
    video_spans = sum(len(rec["spans"]) for rec in corpus) - written_spans

    return {
        "snapshot_id": snapshot_id,
        "status": "PROVISIONAL",
        "corpus_label": "CURRENTLY AVAILABLE PUBLIC-SAFE CORPUS",
        "protocol_version": "1.3",
        "ontology_version": "sabr_emotion_hierarchy_v1",
        "mapping_version": "RESEARCHER_RAW_TO_SABR_v1",
        "data_version": "public_github_corpus_2026-08",
        "creation_timestamp": datetime.now(timezone.utc).isoformat(),
        "corpus_counts": {
            "core_research_spans": len(all_spans),
            "narrative_units": len(narrative_ids),
            "researcher_silver_spans": len(all_spans),
            "written_spans": written_spans,
            "video_origin_spans": video_spans,
        },
        "excluded_narratives": sorted(EXCLUDED),
        "expert_holdout_narratives": sorted(expert_holdout),
        "expert_holdout_status": "PROVISIONAL — not verified against Bahzad source",
        "expert_holdout_note": (
            "Holdout narratives are PLACEHOLDER until Annotation/Bahzad Annotations/ "
            "is synced and audited. Do NOT treat as final."
        ),
        "modality_counts": {"written_text": written_spans, "video_spoken": video_spans},
        "annotation_authority_counts": {
            "researcher_silver": len(all_spans),
            "expert_validated": "BLOCKED — expert data not in repo",
        },
        "narrative_ids": narrative_ids,
        "spans": all_spans,
    }


def generate_folds(snapshot: dict[str, Any], expert_holdout: set[str]) -> dict[str, Any]:
    train_narratives = [
        nid for nid in snapshot["narrative_ids"] if nid not in expert_holdout
    ]
    groups: dict[str, list[str]] = {}
    for nid in train_narratives:
        gk = grouping_key(nid)
        groups.setdefault(gk, []).append(nid)

    group_keys = sorted(groups.keys())
    rng = random.Random(FOLD_SEED)
    rng.shuffle(group_keys)

    folds: list[dict[str, Any]] = [{"fold_id": i, "narrative_groups": [], "span_ids": []} for i in range(N_FOLDS)]
    for idx, gk in enumerate(group_keys):
        fold_idx = idx % N_FOLDS
        folds[fold_idx]["narrative_groups"].append(gk)
        folds[fold_idx]["narrative_groups"] = sorted(set(folds[fold_idx]["narrative_groups"]))

    span_by_narrative: dict[str, list[str]] = {}
    for span in snapshot["spans"]:
        span_by_narrative.setdefault(span["narrative_id"], []).append(span["span_id"])

    for fold in folds:
        span_ids = []
        for gk in fold["narrative_groups"]:
            for nid in groups.get(gk, [gk] if gk not in N05_FAMILY else []):
                span_ids.extend(span_by_narrative.get(nid, []))
            if gk == "N05_family":
                for nid in N05_FAMILY:
                    if nid in train_narratives:
                        span_ids.extend(span_by_narrative.get(nid, []))
        fold["span_ids"] = sorted(set(span_ids))

    holdout_spans = []
    for nid in expert_holdout:
        holdout_spans.extend(span_by_narrative.get(nid, []))

    return {
        "fold_config_id": f"folds_{snapshot['snapshot_id']}",
        "status": "PROVISIONAL",
        "final_methodological_folds": False,
        "regenerate_required_after": "Bahzad expert source sync and holdout verification",
        "seed": FOLD_SEED,
        "n_folds": N_FOLDS,
        "expert_holdout_narratives": sorted(expert_holdout),
        "expert_holdout_status": "PROVISIONAL — not verified against Bahzad source",
        "expert_holdout_span_ids": sorted(holdout_spans),
        "folds": folds,
        "leakage_checks": {
            "expert_holdout_disjoint_from_folds": all(
                not set(fold["span_ids"]) & set(holdout_spans) for fold in folds
            ),
            "n40_excluded": True,
            "n20_included": "N20" in snapshot["narrative_ids"],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS)
    args = parser.parse_args(argv)

    corpus = load_corpus(args.corpus_dir)
    expert_holdout = EXPERT_HOLDOUT_PROVISIONAL
    snapshot = create_snapshot(corpus, expert_holdout)
    folds = generate_folds(snapshot, expert_holdout)

    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    FOLD_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

    snap_path = SNAPSHOT_DIR / f"{snapshot['snapshot_id']}.json"
    fold_path = FOLD_DIR / f"{folds['fold_config_id']}.json"
    manifest_path = MANIFEST_DIR / "corpus_manifest_v1.json"

    with snap_path.open("w", encoding="utf-8") as handle:
        json.dump(snapshot, handle, ensure_ascii=False, indent=2)
    with fold_path.open("w", encoding="utf-8") as handle:
        json.dump(folds, handle, ensure_ascii=False, indent=2)
    with manifest_path.open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "manifest_version": "1.0.0",
                "snapshot": snap_path.name,
                "folds": fold_path.name,
                "excluded": sorted(EXCLUDED),
                "expert_holdout": sorted(expert_holdout),
            },
            handle,
            indent=2,
        )

    print(f"Snapshot: {snap_path}")
    print(f"Folds: {fold_path}")
    print(f"Spans: {snapshot['corpus_counts']['core_research_spans']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
