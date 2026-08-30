#!/usr/bin/env python3
"""Generate thesis chapter scaffolding as Word documents."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.shared import Pt

THESIS_DIR = Path(__file__).resolve().parent.parent / "Thesis"

CHAPTERS = {
    "00_THESIS_MASTER_INDEX.docx": {
        "title": "Thesis Master Index",
        "sections": [
            ("Document Control", "Protocol v1.3 — Preparation phase. No experimental results yet."),
            ("Chapter Index", "See individual chapter files 01–13 and Error Analysis Casebook."),
        ],
    },
    "01_Introduction.docx": {
        "title": "Chapter 1: Introduction",
        "sections": [
            ("Context", "Gaza and Palestinian narrative context; emotion detection in humanitarian NLP."),
            ("Problem Statement", "Cultural bias in LLM affective NLP for Palestinian Arabic narratives."),
            ("Research Aim", "Culturally aware LLMs for emotion detection in Palestinian narratives from Gaza."),
            ("Research Questions", "[To be finalized with supervisor — aligned with Protocol v1.3]"),
            ("Contributions", "[Pending experimental results — structure prepared]"),
            ("Thesis Structure", "Overview of chapters 1–13."),
        ],
    },
    "02_Literature_Review.docx": {
        "title": "Chapter 2: Literature Review",
        "sections": [
            ("Emotion Detection", "General and Arabic emotion detection literature."),
            ("Palestinian Arabic", "Dialect, cultural specificity, Nakba-NLP 2025 proceedings."),
            ("LLMs and Cultural Bias", "Cultural bias in affective NLP; CuLEmo (Belay et al. 2025)."),
            ("SABR, Resilience, Sumud", "Cultural concepts in Palestinian discourse."),
            ("PEFT: LoRA and DoRA", "Parameter-efficient adaptation methods."),
            ("Evaluation", "Span-level multi-label affect evaluation."),
            ("References Pending", "See References.txt and 12_References.docx for verified sources."),
        ],
    },
    "03_Research_Questions_and_Contributions.docx": {
        "title": "Chapter 3: Research Questions and Contributions",
        "sections": [
            ("Primary Research Questions", "[Aligned with Protocol v1.3 experimental structure E0–E6]"),
            ("Contributions", "[AWAITING EXPERIMENTAL RESULTS]"),
        ],
    },
    "04_Methodology.docx": {
        "title": "Chapter 4: Methodology",
        "sections": [
            ("Corpus", "249 spans, 48 narrative units; N40 excluded, N20 included."),
            ("Pseudonymization", "Three-tier data architecture: original, pseudonymized, public-safe."),
            ("Annotation", "Researcher silver + Bahzad expert validation (19 units)."),
            ("Expert Validation Export", "Complete pseudonymized narrative with expert corrections applied."),
            ("Span-First Design", "Primary modelling unit is SPAN."),
            ("Ontology", "sabr_emotion_hierarchy_v1 (SABR_AFFECT_ONTOLOGY_v1)."),
            ("Evaluation Metrics", "Macro-F1, micro-F1, Jaccard, Hamming loss, exact match."),
            ("Leakage Prevention", "Expert holdout; training-fold-only few-shot."),
            ("RAG Prohibition", "RAG explicitly prohibited per Protocol v1.3."),
        ],
    },
    "05_Corpus_and_Annotation.docx": {
        "title": "Chapter 5: Corpus and Annotation",
        "sections": [
            ("Corpus Statistics", "249 spans; 48 narratives; 27 written; 222 video-origin."),
            ("Modality", "written_text vs video_spoken distinction preserved."),
            ("Expert Validation", "[Pending Bahzad annotation sync]"),
            ("Label Distribution", "[AWAITING FINAL SNAPSHOT]"),
        ],
    },
    "06_Experimental_Design.docx": {
        "title": "Chapter 6: Experimental Design",
        "sections": [
            ("E0 — Encoder Baselines", "AraBERT, MARBERTv2, CAMeLBERT, EmotionRoBERTa"),
            ("E1 — Generic Generative Baseline", "Generic prompting"),
            ("E2 — Cultural Calibration", "Culturally-aware prompting"),
            ("E3 — Lexicon Adaptation", "Static Palestinian Arabic cultural/emotion lexicon"),
            ("E4 — Few-Shot Adaptation", "Training-fold examples only"),
            ("E5/E6 — PEFT", "LoRA and DoRA on generative base models"),
            ("Status", "READY_FOR_AUTHORIZATION — no experiments executed"),
        ],
    },
    "07_Results.docx": {
        "title": "Chapter 7: Results",
        "sections": [
            ("Overview", "[AWAITING EXPERIMENTAL RESULTS]"),
            ("Corpus Statistics Table", "[Placeholder]"),
            ("Model Comparison", "[Placeholder]"),
            ("Expert Evaluation", "[Placeholder — 14 atomic + 5 merged units]"),
        ],
    },
    "08_Error_Analysis_and_Dialect_Analysis.docx": {
        "title": "Chapter 8: Error Analysis and Dialect Analysis",
        "sections": [
            ("Error Taxonomy Framework", "Grief, despair, fear, anger, uncertainty, resilience, religious/dialect expressions."),
            ("N20 Sensitivity Analysis Framework", "With N20 vs without N20 — not yet run."),
            ("Written vs Video Analysis", "Modality asymmetry explicitly accounted."),
            ("Results", "[AWAITING EXPERIMENTAL RESULTS]"),
        ],
    },
    "09_Discussion.docx": {
        "title": "Chapter 9: Discussion",
        "sections": [
            ("Interpretation", "[AWAITING EXPERIMENTAL RESULTS]"),
            ("Cultural Calibration Findings", "[Placeholder]"),
            ("Limitations", "Modality asymmetry; dialect variation; annotation ambiguity."),
        ],
    },
    "10_Ethics_Data_Governance_and_Reproducibility.docx": {
        "title": "Chapter 10: Ethics, Data Governance, and Reproducibility",
        "sections": [
            ("Ethics", "Pseudonymization; three-tier data separation; no reversibility in public outputs."),
            ("Data Governance", "Expert raw data immutability; validated export as merged artifact."),
            ("Reproducibility", "Snapshot, folds, seed, protocol version, ontology version tracking."),
        ],
    },
    "11_Conclusion_and_Future_Work.docx": {
        "title": "Chapter 11: Conclusion and Future Work",
        "sections": [
            ("Summary", "[AWAITING EXPERIMENTAL RESULTS]"),
            ("Future Work", "Emotional arc analysis; media framing (BLOCKED — no matched corpus)."),
        ],
    },
    "12_References.docx": {
        "title": "Chapter 12: References",
        "sections": [
            ("Verified References", "See References.txt in repository root."),
        ],
    },
    "13_Appendices.docx": {
        "title": "Chapter 13: Appendices",
        "sections": [
            ("Appendix A", "Ontology and mapping registries"),
            ("Appendix B", "Experiment registry"),
            ("Appendix C", "Reproducibility metadata schema"),
        ],
    },
    "08_Error_Analysis_Casebook.docx": {
        "title": "Error Analysis Casebook",
        "sections": [
            ("Framework", "Case-level error taxonomy for post-experiment population."),
            ("Cases", "[AWAITING EXPERIMENTAL RESULTS]"),
        ],
    },
}


def build_chapter(path: Path, title: str, sections: list[tuple[str, str]]) -> None:
    doc = Document()
    doc.add_heading(title, level=0)
    doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d')} | Status: PREPARATION DRAFT")
    doc.add_paragraph(
        "This document is a preparation scaffold. No experimental results are reported. "
        "Placeholders marked [AWAITING EXPERIMENTAL RESULTS] must not be populated until "
        "formal experiment authorization."
    )
    for heading, body in sections:
        doc.add_heading(heading, level=1)
        p = doc.add_paragraph(body)
        for run in p.runs:
            run.font.size = Pt(11)
    doc.save(path)


def main() -> None:
    THESIS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, spec in CHAPTERS.items():
        build_chapter(THESIS_DIR / filename, spec["title"], spec["sections"])
        print(f"Created: {filename}")
    print(f"Total chapters: {len(CHAPTERS)}")


if __name__ == "__main__":
    main()
