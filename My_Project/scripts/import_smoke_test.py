#!/usr/bin/env python3
"""Technical import smoke test — no model download, no research inference."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone


def check_import(module: str) -> dict:
    try:
        __import__(module)
        return {"module": module, "status": "PASS", "error": None}
    except ImportError as exc:
        return {"module": module, "status": "FAIL", "error": str(exc)}


def main() -> int:
    results = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "test_type": "import_only_no_download",
        "research_corpus_used": False,
        "api_cost_usd": 0,
        "checks": [],
    }

    for mod in ("jsonschema", "flask", "docx", "pytest"):
        results["checks"].append(check_import(mod))

    optional = []
    for mod in ("torch", "transformers", "peft", "accelerate", "openai"):
        optional.append(check_import(mod))
    results["optional_ml_packages"] = optional

    try:
        import torch
        results["cuda_available"] = torch.cuda.is_available()
        results["torch_version"] = torch.__version__
    except ImportError:
        results["cuda_available"] = None
        results["torch_version"] = None

    print(json.dumps(results, indent=2))
    core_fail = [c for c in results["checks"] if c["status"] == "FAIL"]
    return 1 if core_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
