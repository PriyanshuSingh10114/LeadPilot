from contextlib import nullcontext
from fastapi.testclient import TestClient
from backend import flow, main
from backend.db import rows
from evaluation.runner import isolated


def test_serverless_batch(monkeypatch):
    with isolated() as c:
        for module in (main, flow):
            monkeypatch.setattr(module, "tx", lambda: nullcontext(c))
        monkeypatch.setenv("SERVERLESS", "1")
        monkeypatch.setenv("MODE", "fixture")
        monkeypatch.setenv("SCHEDULER_SECRET", "scheduler" * 4)
        monkeypatch.setenv("API_TOKEN", "operator" * 4)
        client = TestClient(main.app)
        route = "/api/internal/process-jobs"
        client.headers["Authorization"] = "Bearer " + "operator" * 4
        assert client.post(route).status_code == 401
        payload = dict(
            message="website owner urgent approved",
            email="qa@example.org",
            event_id="one",
            source_id="qa",
        )
        capture = "/api/webhooks/website"
        assert client.post(capture, json=payload).json()["batch"]["processed"] == 2
        assert client.post(capture, json=payload).json()["duplicate"]
        assert len(rows(c, "messages")) == 2
        client.headers["Authorization"] = "Bearer " + "scheduler" * 4
        assert client.get("/api/dashboard").status_code == 401
        assert client.post(route).json()["processed"] == 0


def test_budget(monkeypatch):
    monkeypatch.setattr(flow, "tx", lambda: nullcontext(None))
    monkeypatch.setattr(flow, "tick", lambda *a, **kw: True)
    assert flow.process_pending_jobs(limit=1)["processed"] == 1
    assert flow.process_pending_jobs(limit=500)["processed"] == 6
    assert flow.process_pending_jobs(budget=0)["processed"] == 0
