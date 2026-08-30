"""LOCAL PREPARATION UTILITY — not the canonical annotation portal.

Canonical portal expected at: Annotation/sabr-annotation-portal/ (not in this repo).
Integrate validated-export into canonical portal when private workspace is synced.
See My_Project/Portal/README.md.
"""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request, send_file

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from validated_export import (  # noqa: E402
    CANONICAL_EXPERT_ID,
    DEFAULT_EXPERT_DIR,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_SOURCE_DIR,
    export_all_validated,
    export_validated_narrative,
    load_expert_annotations,
    narrative_short_id,
    validated_filename,
)

app = Flask(__name__)

INDEX_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>SABR Annotation Portal — Preparation</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; }
    h1 { color: #1a1a2e; }
    .status { padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.85rem; }
    .source { background: #e8e8e8; }
    .researcher { background: #fff3cd; }
    .validated { background: #d4edda; }
    .blocked { background: #f8d7da; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { border: 1px solid #ddd; padding: 0.5rem; text-align: left; }
    th { background: #f5f5f5; }
    button, .btn { padding: 0.4rem 0.8rem; cursor: pointer; margin: 0.1rem; }
    .actions { margin: 1rem 0; }
    .legend { margin: 1rem 0; font-size: 0.9rem; }
  </style>
</head>
<body>
  <h1>SABR Annotation Portal</h1>
  <p>Expert ID: <strong>{{ expert_id }}</strong> | Protocol v1.3 — Preparation Mode</p>

  <div class="legend">
    Status legend:
    <span class="status source">Pseudonymized Source</span>
    <span class="status researcher">Researcher Annotated</span>
    <span class="status validated">EXP001 — Validated</span>
    <span class="status blocked">Export Blocked</span>
  </div>

  <div class="actions">
    <a class="btn" href="/api/validated/download-all">Download All Validated (ZIP)</a>
    <button onclick="location.reload()">Refresh</button>
  </div>

  <table>
    <thead>
      <tr>
        <th>Narrative</th>
        <th>Status</th>
        <th>Expert Annotation</th>
        <th>Validated Export</th>
        <th>Actions</th>
      </tr>
    </thead>
    <tbody>
      {% for row in rows %}
      <tr>
        <td>{{ row.narrative_id }}</td>
        <td><span class="status {{ row.status_class }}">{{ row.status_label }}</span></td>
        <td>{{ row.expert_status }}</td>
        <td>{{ row.export_status }}</td>
        <td>
          {% if row.can_download %}
          <a class="btn" href="/api/validated/download/{{ row.short_id }}">Download</a>
          {% else %}
          <span title="{{ row.block_reason }}">—</span>
          {% endif %}
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</body>
</html>
"""


def _narrative_rows() -> list[dict]:
    expert_anns = load_expert_annotations(DEFAULT_EXPERT_DIR)
    rows = []
    for source_path in sorted(DEFAULT_SOURCE_DIR.glob("*/*.annotated.json")):
        with source_path.open(encoding="utf-8") as handle:
            source = json.load(handle)
        nid = source.get("narrative_id", source_path.stem)
        short = narrative_short_id(nid)
        has_expert = short in expert_anns
        has_researcher = bool(source.get("segments"))

        if has_expert:
            status_class = "validated"
            status_label = f"{CANONICAL_EXPERT_ID} — Validated"
        elif has_researcher:
            status_class = "researcher"
            status_label = "Researcher Annotated"
        else:
            status_class = "source"
            status_label = "Pseudonymized Source"

        validated_path = DEFAULT_OUTPUT_DIR / validated_filename(nid, CANONICAL_EXPERT_ID)
        can_download = validated_path.is_file()
        block_reason = "" if can_download else (
            "No expert annotation" if not has_expert else "Export gate failed or not yet exported"
        )

        rows.append(
            {
                "narrative_id": nid,
                "short_id": short,
                "status_class": status_class,
                "status_label": status_label,
                "expert_status": "Present" if has_expert else "Missing",
                "export_status": "Available" if can_download else "Blocked",
                "can_download": can_download,
                "block_reason": block_reason,
                "source_path": str(source_path),
            }
        )
    return rows


@app.route("/")
def index():
    return render_template_string(INDEX_TEMPLATE, rows=_narrative_rows(), expert_id=CANONICAL_EXPERT_ID)


@app.route("/api/narratives")
def api_narratives():
    return jsonify(_narrative_rows())


@app.route("/api/validated/export-all", methods=["POST"])
def api_export_all():
    registry = export_all_validated()
    return jsonify(registry)


@app.route("/api/validated/download/<short_id>")
def api_download_one(short_id: str):
    for row in _narrative_rows():
        if row["short_id"] == short_id and row["can_download"]:
            path = DEFAULT_OUTPUT_DIR / validated_filename(row["narrative_id"], CANONICAL_EXPERT_ID)
            return send_file(path, as_attachment=True, download_name=path.name)
    return jsonify({"error": f"No validated export available for {short_id}"}), 404


@app.route("/api/validated/download-all")
def api_download_all():
    export_all_validated()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(DEFAULT_OUTPUT_DIR.glob(f"*_{CANONICAL_EXPERT_ID}.validated.json")):
            zf.write(path, arcname=path.name)
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"Validated_Exports_{CANONICAL_EXPERT_ID}.zip",
    )


def create_app() -> Flask:
    return app


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
