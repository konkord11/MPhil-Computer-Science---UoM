"""Tests for validated expert export pipeline."""

from __future__ import annotations

import copy
import io
import json
import zipfile
from pathlib import Path

import pytest

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from validated_export import (  # noqa: E402
    CANONICAL_EXPERT_ID,
    apply_corrections,
    attach_expert_validation,
    export_validated_narrative,
    validated_filename,
    validate_export_gate,
)


MINIMAL_SOURCE = {
    "schema_version": "SABR_v1.2_prototype",
    "narrative_id": "Narrative01_Pseudonymized",
    "segments": [
        {
            "segment_id": "Narrative01_seg01",
            "spans": [
                {
                    "span_id": "Narrative01_s01",
                    "text_ar": "أصل النص",
                    "affective_signals": {"affect_type": "grief_sadness"},
                },
                {
                    "span_id": "Narrative01_s02",
                    "text_ar": "نص ثاني",
                    "affective_signals": {"affect_type": "shock"},
                },
            ],
        }
    ],
    "speaker_profile": {"gender": "female"},
}


MINIMAL_EXPERT = {
    "narrative_id": "N01",
    "expert_id": "EXP001",
    "validation_status": "validated",
    "validated_at": "2026-01-15T10:00:00Z",
    "notes": ["Expert reviewed grief label"],
    "decisions": {"sabr_present": True, "sabr_type": "faith_sabr"},
    "expert_sabr_decision": True,
    "expert_sabr_type": "faith_sabr",
    "expert_sabr_note": "Clear sabr framing in martyrdom language",
    "corrections": [
        {
            "field_path": "segments.0.spans.0.affective_signals.affect_type",
            "original_value": "grief_sadness",
            "corrected_value": "grief_sadness",
            "expert_note": "Confirmed",
        },
        {
            "field_path": "segments.0.spans.1.text_ar",
            "original_value": "نص ثاني",
            "corrected_value": "نص ثاني مصحح",
            "expert_note": "Minor transcription fix",
        },
    ],
}


class TestSourcePreservation:
    def test_uncorrected_fields_identical(self):
        merged, _ = apply_corrections(MINIMAL_SOURCE, MINIMAL_EXPERT["corrections"])
        assert merged["speaker_profile"]["gender"] == "female"
        assert merged["segments"][0]["spans"][0]["text_ar"] == "أصل النص"
        assert merged["segments"][0]["spans"][1]["affective_signals"]["affect_type"] == "shock"


class TestCorrectionApplication:
    def test_corrections_applied(self):
        merged, fields = apply_corrections(MINIMAL_SOURCE, MINIMAL_EXPERT["corrections"])
        assert merged["segments"][0]["spans"][1]["text_ar"] == "نص ثاني مصحح"
        assert "segments.0.spans.1.text_ar" in fields


class TestExpertProvenance:
    def test_expert_id_and_status(self, tmp_path: Path):
        source_path = tmp_path / "source.json"
        source_path.write_text(json.dumps(MINIMAL_SOURCE), encoding="utf-8")
        out_path, entry = export_validated_narrative(
            source_path, MINIMAL_EXPERT, CANONICAL_EXPERT_ID, tmp_path / "out"
        )
        assert out_path is not None
        data = json.loads(out_path.read_text(encoding="utf-8"))
        assert data["expert_validation"]["expert_id"] == "EXP001"
        assert data["expert_validation"]["validated"] is True


class TestSabrDecision:
    def test_sabr_preserved(self, tmp_path: Path):
        source_path = tmp_path / "source.json"
        source_path.write_text(json.dumps(MINIMAL_SOURCE), encoding="utf-8")
        out_path, _ = export_validated_narrative(
            source_path, MINIMAL_EXPERT, CANONICAL_EXPERT_ID, tmp_path / "out"
        )
        data = json.loads(out_path.read_text(encoding="utf-8"))
        assert data["expert_sabr_decision"] is True
        assert data["expert_sabr_type"] == "faith_sabr"


class TestFilename:
    def test_naming_convention(self):
        name = validated_filename("Narrative01_Pseudonymized", "EXP001")
        assert name == "Narrative01_EXP001.validated.json"


class TestExportGate:
    def test_blocks_without_expert(self):
        passes, reasons = validate_export_gate(MINIMAL_SOURCE, None, "EXP001", "N01")
        assert not passes
        assert any("No expert" in r for r in reasons)

    def test_passes_with_valid_expert(self):
        passes, reasons = validate_export_gate(MINIMAL_SOURCE, MINIMAL_EXPERT, "EXP001", "N01")
        assert passes
        assert not reasons


class TestRawPreservation:
    def test_source_unchanged_after_export(self, tmp_path: Path):
        source_copy = copy.deepcopy(MINIMAL_SOURCE)
        source_path = tmp_path / "source.json"
        source_path.write_text(json.dumps(MINIMAL_SOURCE), encoding="utf-8")
        export_validated_narrative(source_path, MINIMAL_EXPERT, CANONICAL_EXPERT_ID, tmp_path / "out")
        reloaded = json.loads(source_path.read_text(encoding="utf-8"))
        assert reloaded == source_copy


class TestZipDownload:
    def test_zip_contains_individual_files(self, tmp_path: Path):
        out_dir = tmp_path / "validated"
        out_dir.mkdir()
        for i in (1, 2, 3):
            (out_dir / f"Narrative0{i}_EXP001.validated.json").write_text(
                json.dumps({"n": i}), encoding="utf-8"
            )
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as zf:
            for path in sorted(out_dir.glob("*_EXP001.validated.json")):
                zf.write(path, arcname=path.name)
        buffer.seek(0)
        with zipfile.ZipFile(buffer) as zf:
            names = zf.namelist()
        assert len(names) == 3
        assert all(n.endswith(".validated.json") for n in names)
        assert not any(n.endswith(".json") and "/" in n for n in names)
