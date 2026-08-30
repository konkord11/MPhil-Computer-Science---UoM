"""Validated expert export pipeline.

Merges pseudonymized source narratives with Bahzad expert corrections
to produce complete validated JSON exports per Protocol v1.3.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_DIR = PROJECT_ROOT.parent / "Narratives_Transcriptions_Public_GitHub"
DEFAULT_EXPERT_DIR = PROJECT_ROOT / "Annotation" / "Bahzad Annotations"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "Data" / "validated_expert"
DEFAULT_REGISTRY = PROJECT_ROOT / "AUDIT" / "VALIDATED_EXPORT_REGISTRY.json"

CANONICAL_EXPERT_ID = "EXP001"
VALIDATED_FILENAME_PATTERN = re.compile(
    r"^Narrative(\d+[A-F]?)_" + CANONICAL_EXPERT_ID + r"\.validated\.json$"
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_json(data: Any) -> str:
    encoded = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def narrative_short_id(narrative_id: str) -> str:
    """Extract N01-style ID from narrative_id like Narrative01_Pseudonymized."""
    match = re.search(r"Narrative(\d+[A-F]?)", narrative_id, re.IGNORECASE)
    if match:
        return f"N{match.group(1)}"
    return narrative_id


def validated_filename(narrative_id: str, expert_id: str = CANONICAL_EXPERT_ID) -> str:
    match = re.search(r"Narrative(\d+[A-F]?)", narrative_id, re.IGNORECASE)
    num = match.group(1) if match else narrative_id
    return f"Narrative{num}_{expert_id}.validated.json"


def deep_get(data: dict[str, Any], field_path: str) -> Any:
    current: Any = data
    for part in field_path.split("."):
        if isinstance(current, dict):
            if part.isdigit():
                current = current[int(part)]
            else:
                current = current.get(part)
        elif isinstance(current, list) and part.isdigit():
            current = current[int(part)]
        else:
            return None
    return current


def deep_set(data: dict[str, Any], field_path: str, value: Any) -> None:
    parts = field_path.split(".")
    current: Any = data
    for part in parts[:-1]:
        if isinstance(current, dict):
            if part.isdigit():
                key = int(part)
                if not isinstance(current.get(str(key)), (dict, list)):
                    current[str(key)] = {}
                current = current[str(key)] if str(key) in current else current[key]
            else:
                if part not in current or not isinstance(current[part], (dict, list)):
                    current[part] = {}
                current = current[part]
        elif isinstance(current, list) and part.isdigit():
            idx = int(part)
            while len(current) <= idx:
                current.append({})
            current = current[idx]
    final = parts[-1]
    if isinstance(current, dict):
        current[final] = value
    elif isinstance(current, list) and final.isdigit():
        current[int(final)] = value


def apply_corrections(
    source: dict[str, Any],
    corrections: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[str]]:
    """Apply expert corrections to a deep copy of source. Returns (merged, corrected_fields)."""
    merged = copy.deepcopy(source)
    corrected_fields: list[str] = []
    for correction in corrections:
        field_path = correction.get("field_path")
        if not field_path:
            continue
        corrected_value = correction.get("corrected_value")
        if corrected_value is None and "value" in correction:
            corrected_value = correction["value"]
        deep_set(merged, field_path, corrected_value)
        corrected_fields.append(field_path)
    return merged, corrected_fields


def attach_expert_validation(
    merged: dict[str, Any],
    expert_annotation: dict[str, Any],
    expert_id: str,
    corrected_fields: list[str],
) -> dict[str, Any]:
    """Attach expert_validation block and SABR decision to merged export."""
    validation_block = {
        "validated": True,
        "expert_id": expert_id,
        "validation_status": expert_annotation.get("validation_status", "validated"),
        "validated_at": expert_annotation.get(
            "validated_at",
            datetime.now(timezone.utc).isoformat(),
        ),
        "notes": expert_annotation.get("notes", expert_annotation.get("expert_notes", [])),
        "decisions": expert_annotation.get("decisions", {}),
        "corrections": expert_annotation.get("corrections", []),
        "corrected_fields": corrected_fields,
    }
    merged["expert_validation"] = validation_block

    sabr = expert_annotation.get("expert_sabr_decision") or expert_annotation.get("sabr_decision")
    if sabr is not None:
        merged["expert_sabr_decision"] = sabr
    for key in (
        "expert_sabr_type",
        "expert_sabr_note",
        "expert_sabr_rationale",
    ):
        if key in expert_annotation:
            merged[key] = expert_annotation[key]

    return merged


def validate_export_gate(
    source: dict[str, Any],
    expert_annotation: dict[str, Any] | None,
    expert_id: str,
    narrative_id: str,
) -> tuple[bool, list[str]]:
    """Return (passes_gate, reasons) for validated export eligibility."""
    reasons: list[str] = []
    if expert_annotation is None:
        reasons.append("No expert annotation exists")
        return False, reasons
    ann_expert = expert_annotation.get("expert_id", expert_annotation.get("annotator_id"))
    if ann_expert and ann_expert != expert_id:
        reasons.append(f"Expert identity mismatch: expected {expert_id}, got {ann_expert}")
    status = expert_annotation.get("validation_status", "")
    if status not in ("validated", "complete", "approved", "final"):
        if not expert_annotation.get("corrections") and not expert_annotation.get("validated"):
            reasons.append(f"Validation status not valid: {status!r}")
    source_nid = source.get("narrative_id", "")
    ann_nid = expert_annotation.get("narrative_id", expert_annotation.get("source_narrative_id", ""))
    if ann_nid and source_nid and ann_nid not in (source_nid, narrative_short_id(source_nid)):
        reasons.append(f"Source narrative mismatch: source={source_nid}, annotation={ann_nid}")
    if reasons:
        return False, reasons
    return True, []


def export_validated_narrative(
    source_path: Path,
    expert_annotation: dict[str, Any],
    expert_id: str = CANONICAL_EXPERT_ID,
    output_dir: Path | None = None,
) -> tuple[Path | None, dict[str, Any]]:
    """Export one validated narrative. Returns (output_path_or_none, registry_entry)."""
    output_dir = output_dir or DEFAULT_OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    with source_path.open(encoding="utf-8") as handle:
        source = json.load(handle)

    narrative_id = source.get("narrative_id", source_path.stem)
    passes, gate_reasons = validate_export_gate(source, expert_annotation, expert_id, narrative_id)

    registry_entry: dict[str, Any] = {
        "narrative_id": narrative_short_id(narrative_id),
        "source_file": str(source_path),
        "source_hash": sha256_file(source_path),
        "expert_id": expert_id,
        "expert_annotation_source": expert_annotation.get("_source_file", "inline"),
        "validation_status": expert_annotation.get("validation_status", "unknown"),
        "validated_file": None,
        "validated_file_hash": None,
        "correction_count": 0,
        "corrected_fields": [],
        "sabr_decision": expert_annotation.get("expert_sabr_decision")
        or expert_annotation.get("sabr_decision"),
        "export_timestamp": datetime.now(timezone.utc).isoformat(),
        "schema_version": source.get("schema_version", "SABR_v1.2_prototype"),
        "ontology_version": "sabr_emotion_hierarchy_v1",
        "mapping_version": "BAHZAD_RAW_TO_SABR_v1",
        "export_gate_passed": passes,
        "export_gate_reasons": gate_reasons,
    }

    if not passes:
        return None, registry_entry

    corrections = expert_annotation.get("corrections", [])
    merged, corrected_fields = apply_corrections(source, corrections)
    merged = attach_expert_validation(merged, expert_annotation, expert_id, corrected_fields)

    out_name = validated_filename(narrative_id, expert_id)
    out_path = output_dir / out_name
    with out_path.open("w", encoding="utf-8") as handle:
        json.dump(merged, handle, ensure_ascii=False, indent=2)

    registry_entry.update(
        {
            "validated_file": str(out_path),
            "validated_file_hash": sha256_file(out_path),
            "correction_count": len(corrections),
            "corrected_fields": corrected_fields,
            "validation_status": "validated",
        }
    )
    return out_path, registry_entry


def load_expert_annotations(expert_dir: Path) -> dict[str, dict[str, Any]]:
    """Load all expert annotation files keyed by narrative short ID."""
    annotations: dict[str, dict[str, Any]] = {}
    if not expert_dir.is_dir():
        return annotations
    for path in sorted(expert_dir.glob("**/*.json")):
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        nid = data.get("narrative_id") or data.get("source_narrative_id", path.stem)
        short = narrative_short_id(str(nid))
        data["_source_file"] = str(path)
        annotations[short] = data
    return annotations


def export_all_validated(
    source_dir: Path | None = None,
    expert_dir: Path | None = None,
    output_dir: Path | None = None,
    expert_id: str = CANONICAL_EXPERT_ID,
) -> dict[str, Any]:
    """Export all eligible validated narratives and write registry."""
    source_dir = source_dir or DEFAULT_SOURCE_DIR
    expert_dir = expert_dir or DEFAULT_EXPERT_DIR
    output_dir = output_dir or DEFAULT_OUTPUT_DIR

    expert_annotations = load_expert_annotations(expert_dir)
    registry: dict[str, Any] = {
        "registry_version": "1.0.0",
        "expert_id": expert_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "exports": [],
        "summary": {
            "total_source_narratives": 0,
            "expert_annotations_found": len(expert_annotations),
            "exports_succeeded": 0,
            "exports_blocked": 0,
        },
    }

    source_files = sorted(source_dir.glob("*/*.annotated.json"))
    registry["summary"]["total_source_narratives"] = len(source_files)

    for source_path in source_files:
        with source_path.open(encoding="utf-8") as handle:
            source = json.load(handle)
        short_id = narrative_short_id(source.get("narrative_id", source_path.stem))
        expert_ann = expert_annotations.get(short_id)
        out_path, entry = export_validated_narrative(
            source_path, expert_ann or {}, expert_id, output_dir
        )
        registry["exports"].append(entry)
        if out_path:
            registry["summary"]["exports_succeeded"] += 1
        else:
            registry["summary"]["exports_blocked"] += 1

    DEFAULT_REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    with DEFAULT_REGISTRY.open("w", encoding="utf-8") as handle:
        json.dump(registry, handle, ensure_ascii=False, indent=2)

    return registry
