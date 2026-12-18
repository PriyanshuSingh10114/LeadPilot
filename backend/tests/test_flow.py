import json, os
import pytest
from fastapi.testclient import TestClient
from backend.main import app, replay
from backend.policy import Event, grade, guard, extract, fixture
from backend.flow import capture, tick, transition
from backend.db import rows, get, uid
from evaluation.runner import isolated, journey, dataset


@pytest.fixture
def c():
    with isolated() as db:
        yield db


hot = "owner website approved urgent"


def add(c, m=hot, x="test", e=None):
    return capture(
        c,
        "website",
        Event(
            source_id=x,
            email=x + "@example.org",
            message=m,
            event_id=e or uid(),
            consent=True,
        ),
    )["id"]


def answer(c, l, m):
    capture(c, "reply", Event(event_id=uid(), source_id=l, kind="reply", message=m), l)


def drain(c):
    for _ in range(10):
        if not tick(c, 100):
            return
    raise AssertionError()


@pytest.mark.parametrize(
    "n,label",
    [(0, "Cold"), (44, "Cold"), (45, "Warm"), (74, "Warm"), (75, "Hot"), (100, "Hot")],
)
def test_bounds(n, label):
    assert grade(n) == label


@pytest.mark.parametrize(
    "text", ["STOP", "unsubscribe", "do not contact me", "message mat karo", "बंद करो"]
)
def test_guard(text):
    assert guard(text) == "optout"


def test_auth(monkeypatch):
    monkeypatch.setenv("API_TOKEN", "a" * 20)
    client = TestClient(app)
    assert client.get("/api/dashboard").status_code == 401
    client.headers["Authorization"] = "Bearer " + "a" * 20
    assert client.post("/api/webhooks/website", json={}).status_code == 422
    assert client.post("/api/webhooks/website", content="x" * 17000).status_code == 413


def test_matrix(c):
    l = add(c)
    with pytest.raises(ValueError):
        transition(c, l, get(c, "leads", l), "MEETING_BOOKED")
    assert not rows(c, "activities")


@pytest.mark.parametrize("fault", ["timeout", "crm", "delivery"])
def test_replay(c, fault):
    l = add(c)
    if fault == "delivery":
        tick(c, 90)
    for i in [100, 110, 120]:
        assert tick(c, i, fault=fault)
    assert get(c, "leads", l)["status"] == "ERROR"
    replay(c, rows(c, "error_queue")[0]["id"])
    drain(c)
    assert len(rows(c, "messages")) == 2
    assert get(c, "leads", l)["status"] == "BOOKING_IN_PROGRESS"


def test_malformed(c):
    l = add(c)
    tick(c, 100, fault="malformed")
    assert get(c, "leads", l)["status"] == "HANDED_OVER"


def test_repair(monkeypatch):
    import openai
    from types import SimpleNamespace as N

    answers = iter(["{}", fixture(hot).model_dump_json()])

    def create(**kw):
        return N(
            choices=[N(message=N(content=next(answers)))],
            usage=N(total_tokens=5, prompt_tokens=3, completion_tokens=2),
            model="test",
        )

    monkeypatch.setattr(
        openai, "OpenAI", lambda **kwargs: N(chat=N(completions=N(create=create)))
    )
    tr = {}
    assert extract(hot, "v2", tr, "live").fit and tr["tokens"] == 10


@pytest.mark.parametrize("before", [True, False])
def test_cancel(c, before):
    l = add(c)
    if not before:
        tick(c, 99)
    answer(c, l, "STOP")
    drain(c)
    assert len(rows(c, "messages")) == 2 and get(c, "leads", l)["optout"]


def test_slot(c):
    for x, status in [("a", "MEETING_BOOKED"), ("b", "HANDED_OVER")]:
        l = add(c, x=x)
        drain(c)
        answer(c, l, "Tuesday 10 IST")
        drain(c)
        assert get(c, "leads", l)["status"] == status
    assert len(rows(c, "bookings")) == 1


def test_cap(c):
    for i in range(4):
        l = add(c, hot + str(i))
        drain(c)
    assert (
        len(rows(c, "messages")) == 7 and get(c, "leads", l)["status"] == "HANDED_OVER"
    )


def test_journeys(c):
    for case in json.loads(dataset.read_text()):
        with c.transaction(force_rollback=True):
            x = journey(c, case, "v2", "fixture")
            if x["id"] != "LP145":
                assert not x["failed"], x
            for trace in rows(c, "workflow_runs"):
                assert trace["data"]["nodes"][-1] == "audit"
                assert "@example.org" not in json.dumps(trace["data"])


def test_conflict(c):
    a = add(c, x="a")
    b = add(c, x="b")
    capture(
        c,
        "website",
        Event(
            source_id="a", event_id="conflict", email="b@example.org", message="Hello"
        ),
    )
    assert all(get(c, "leads", l)["status"] == "HANDED_OVER" for l in [a, b])


def test_deadline_reuses_validated_facts(c, monkeypatch):
    l = add(c, "website owner urgent")
    drain(c)
    before = get(c, "leads", l)
    assert before["status"] == "AWAITING_CLARIFICATION"
    monkeypatch.setattr("backend.flow.extract", lambda *_: pytest.fail("unexpected inference"))
    assert tick(c, before["deadline"] + 1)
    assert tick(c, before["deadline"] + 2)
    after = get(c, "leads", l)
    assert after["points"] == before["points"]
    assert after["status"] == "BOOKING_IN_PROGRESS"
    assert rows(c, "workflow_runs", l)[-1]["data"]["reused_qualification"]


def test_scope_before_budget(c, monkeypatch):
    facts = fixture("website")
    facts.fit = None
    monkeypatch.setattr("backend.flow.extract", lambda *_: facts)
    l = add(c, "need design help")
    drain(c)
    assert get(c, "leads", l)["asked"] == ["fit"]


def test_health_has_no_crm_access():
    client = TestClient(app)
    assert client.get("/healthz").json() == {"status":"ok"}
    assert client.get("/api/dashboard").status_code == 401
