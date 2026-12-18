"""Only publish fields from the public, frozen assessment report."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "evaluation/results/comparison.json").read_text())
output = {}
for version in ("v1", "v2"):
    r = data[version]
    assert r["mode"] == "live" and len(r["cases"]) == 45
    output[version] = {
        k: r[k] for k in ("version", "mode", "model", "metrics", "matrix", "classes")
    }
    output[version]["cases"] = [
        {k: x[k] for k in ("id", "expected", "actual", "failed")} for x in r["cases"]
    ]
target = root / "frontend/public/published-evaluation.json"
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps(output, indent=2))
