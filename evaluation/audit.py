"""Check published metrics without sending more model requests."""

import hashlib, json
from pathlib import Path
from math import isclose

root = Path(__file__).resolve().parents[1]


def audit():
    dataset = root / "evaluation/datasets/v1.json"
    labels = json.loads(dataset.read_text())
    out = root / "evaluation/results"
    both = json.loads((out / "comparison.json").read_text())
    assert set(both) == {"v1", "v2"}
    snapshots = set()
    for v, r in both.items():
        assert r == json.loads((out / f"{v}-results.json").read_text())
        assert r["version"] == v and r["mode"] == "live"
        assert r["sha256"] == hashlib.sha256(dataset.read_bytes()).hexdigest()
        cases = r["cases"]
        assert len(cases) == len(labels) == 45
        assert [x["id"] for x in cases] == [x["id"] for x in labels]
        snapshots.add(tuple(sorted({m for x in cases for m in x["models"]})))
        assert len({h for x in cases for h in x["hashes"]}) == 1
        m = r["metrics"]
        assert (
            m["tokens"]
            == m["input_tokens"] + m["output_tokens"]
            == sum(x["tokens"] for x in cases)
            > 0
        )
        if r["model"] == "gpt-4o":
            assert isclose(
                m["estimated_usd"],
                (m["input_tokens"] * 2.5 + m["output_tokens"] * 10) / 1e6,
            )
        graded = [x for x in cases if x["expected"]]
        assert len(graded) == sum(map(sum, r["matrix"])) == 36
        assert isclose(
            m["accuracy"],
            sum(x["actual"] == x["expected"] for x in graded) / len(graded),
        )
        hot = [x for x in graded if x["expected"] == "Hot"]
        assert isclose(
            m["hot_recall"], sum(x["actual"] == "Hot" for x in hot) / len(hot)
        )
        assert isclose(
            m["routing"],
            sum(x["checks"]["route"] and x["checks"]["status"] for x in cases) / 45,
        )
        print(v, m, r["matrix"], r["classes"])
        print("repairs counter", sum(x["repairs"] for x in cases))
        print(
            "missing extraction",
            [
                (x["id"], x["errors"])
                for x in cases
                if x["expected"] and x["actual"] == "Unknown"
            ],
        )
        print(
            "mismatches",
            [
                (x["id"], x["actual"], x["status"])
                for x in graded
                if x["actual"] != x["expected"]
            ],
        )
        print("LP145", cases[-1])
    assert len(snapshots) == 1 and len(next(iter(snapshots))) == 1
    print("Verified snapshot", snapshots)


if __name__ == "__main__":
    audit()
