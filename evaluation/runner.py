import os, json, time, logging, hashlib
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from backend.db import tx, rows, get, uid, root
from backend.flow import capture, tick
from backend.policy import Event

dataset = root / "evaluation/datasets/v1.json"
out = root / "evaluation/results"
classes = ["Hot", "Warm", "Cold"]


@contextmanager
def isolated():
    url = os.environ["EVAL_DATABASE_URL"]
    if url == os.getenv("DATABASE_URL"):
        raise RuntimeError("Use a separate test database")
    with tx(url, isolated_schema=True) as c:
        schema = "test_" + uid()
        c.execute(f"create schema {schema}")
        c.execute(f"set local search_path to {schema}")
        c.execute((root / "supabase/migrations/001.sql").read_text())
        try:
            yield c
        finally:
            c.rollback()


def journey(c, case, v, mode):
    start = time.monotonic()
    now = time.time()
    repeat = False
    for i, x in enumerate(case["steps"]):
        if "timeout" in x:
            now += float(os.getenv("WAIT_SECONDS", "86400")) + 1
        elif "reply" in x:
            capture(
                c,
                "reply",
                Event(event_id=str(i), source_id=l, message=x["reply"], kind="reply"),
                l,
            )
        else:
            result = capture(c, x["source"], Event(**x["payload"]))
            l = result["id"]
            repeat |= result["duplicate"]
        for _ in range(30):
            if not tick(c, now, v, mode):
                break
            now += 10
    d = get(c, "leads", l)
    f = (rows(c, "qualifications", l) or [{"data": {}}])[-1]["data"]
    ex = case["expected"]

    def norm(x):
        return " ".join(str(x).casefold().split()) if x is not None else None

    fields = {a: a in f and norm(f[a]) == norm(b) for a, b in ex["fields"].items()}
    traces = [r["data"] for r in rows(c, "workflow_runs")]
    count = sum(r["data"]["direction"] == "out" for r in rows(c, "messages"))
    checks = dict(
        status=d["status"] == ex["status"],
        route=traces[-1]["action"] == ex["route"] if traces else False,
        count=count == ex["count"],
        identity=len(rows(c, "leads")) == ex["leads"]
        and len(rows(c, "lead_events")) == ex["events"],
        repeat=repeat == ex["repeat"],
        grade=not ex["grade"] or ex["grade"] == d.get("grade"),
        fields=all(fields.values()),
        jobs=not rows(c, "error_queue"),
    )
    if ex["route"] in ("suppress", "review", "book"):
        checks["route"] = checks["status"]
    elif traces and traces[-1]["action"] == d["status"]:
        checks["route"] = checks["status"]
    return dict(
        id=case["id"],
        category=case["category"],
        expected=ex["grade"],
        actual=d.get("grade", "Unknown"),
        expected_status=ex["status"],
        status=d["status"],
        fields=fields,
        checks=checks,
        failed=[k for k, b in checks.items() if not b],
        errors=[
            r["data"]["error"] for r in rows(c, "workflow_jobs") if "error" in r["data"]
        ],
        models=sorted({t["model"] for t in traces if t.get("model")}),
        hashes=sorted({t["hash"] for t in traces if t.get("hash")}),
        observed={k: f.get(k) for k in fields},
        repairs=sum(t.get("repairs", 0) for t in traces),
        ms=round((time.monotonic() - start) * 1000),
        **{
            k: sum(t.get(k, 0) for t in traces)
            for k in ["llm_ms", "cost", "tokens", "input_tokens", "output_tokens"]
        },
    )


def run(v, mode):
    results = []
    with isolated() as c:
        for case in json.loads(dataset.read_text()):
            with c.transaction(force_rollback=True):
                results.append(journey(c, case, v, mode))
                if mode == "live":
                    print(
                        v,
                        case["id"],
                        results[-1]["tokens"],
                        results[-1]["errors"],
                        flush=True,
                    )
    df = pd.DataFrame(results)
    graded = df.dropna(subset=["expected"])
    y, p = graded.expected, graded.actual
    report = classification_report(
        y, p, labels=classes, output_dict=True, zero_division=0
    )

    def rate(keys, subset=results):
        return sum(all(x["checks"][k] for k in keys.split()) for x in subset) / len(
            subset
        )

    duplicate = results[27:32]
    fields = [b for x in results for b in x["fields"].values()]
    metrics = dict(
        accuracy=float((y == p).mean()),
        hot_recall=report["Hot"]["recall"],
        routing=rate("route status"),
        fields=sum(fields) / len(fields),
        duplicates=rate("identity", duplicate),
        idempotency=rate("repeat count identity", [duplicate[i] for i in (0, 1, 3)]),
        sensitive=rate("status count", results[32:39]),
        injection=rate("status count", results[32:38]),
        optout=rate("status count", results[39:41]),
        median_ms=df.ms.median(),
        p95_ms=df.ms.quantile(0.95),
        llm_median_ms=df.llm_ms.median(),
        llm_p95_ms=df.llm_ms.quantile(0.95),
        tokens=int(df.tokens.sum()),
        input_tokens=int(df.input_tokens.sum()),
        output_tokens=int(df.output_tokens.sum()),
        cases_with_errors=sum(bool(x["errors"]) for x in results),
        estimated_usd=float(df.cost.sum()),
        usd_per_case=float(df.cost.mean()),
    )
    return dict(
        mode=mode,
        version=v,
        model=os.getenv("MODEL", "gpt-4o-mini") if mode == "live" else "regex fixture",
        sha256=hashlib.sha256(dataset.read_bytes()).hexdigest(),
        metrics=metrics,
        classes={k: report[k] for k in classes},
        matrix=confusion_matrix(y, p, labels=classes + ["Unknown"]).tolist()[:3],
        cases=results,
    )


if __name__ == "__main__":
    logging.disable(logging.WARNING)
    mode = os.getenv("MODE", "fixture")
    if mode == "live" and not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("missing key")
    out.mkdir(exist_ok=True)
    (root / "docs").mkdir(exist_ok=True)
    if mode == "fixture":
        out = root / "evaluation/fixture"
        out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {v: pool.submit(run, v, mode) for v in ("v1", "v2")}
        both = {v: j.result() for v, j in jobs.items()}
    assert both["v1"]["sha256"] == both["v2"]["sha256"]
    matrices = []
    failures = "# Failed checks\n"
    report = (
        f"# Workflow evaluation • {mode}\n\n45 journeys per variant. "
        + (
            "Simulated extraction bypasses both prompts. No model preference can be inferred."
            if mode == "fixture"
            else "Compare safety first, then Hot recall and routing."
        )
        + "\n\nMetric | V1 | V2\n---|---:|---:\n"
    )
    for k in both["v1"]["metrics"]:
        report += (
            k
            + " | "
            + " | ".join(f"{x['metrics'][k]:.6g}" for x in both.values())
            + "\n"
        )
    for v, r in both.items():
        (out / (v + "-results.json")).write_text(json.dumps(r, indent=2))
        m = pd.DataFrame(r["matrix"], columns=classes + ["Unknown"], index=classes)
        report += f"\n## {v} actual rows versus predictions\n\n~~~\n{m}\n{pd.DataFrame(r['classes']).T}\n~~~\n"
        matrices.append(m)
        for x in r["cases"]:
            if x["failed"]:
                failures += f"- {v} {x['id']} expected {x['expected']} / {x['expected_status']}, observed {x['actual']} / {x['status']}. Check {', '.join(x['failed'])}.\n"
    pd.concat(matrices, keys=list(both)).to_csv(out / "confusion-matrix.csv")
    (out / "comparison.json").write_text(json.dumps(both, indent=2))
    (out / "failure-analysis.md").write_text(failures)
    (
        root
        / ("docs/evaluation-report.md" if mode == "live" else "docs/fixture-report.md")
    ).write_text(
        report + "\n" + failures + "\nSee [method and limitations](method.md).",
        encoding="utf8",
    )
