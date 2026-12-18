import os, json, time, secrets
from collections import deque
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.cors import CORSMiddleware
from typing import Literal
from .db import tx, rows, get, put, root
from .policy import Event
from .flow import capture, transition, process_pending_jobs
import psycopg

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
calls = deque()


@app.exception_handler(RequestValidationError)
@app.exception_handler(ValueError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Invalid payload or transition"}, 422)


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method == "GET" and request.url.path == "/healthz":
        return JSONResponse({"status": "ok"})
    scheduler = request.url.path == "/api/internal/process-jobs"
    token = os.getenv("SCHEDULER_SECRET" if scheduler else "API_TOKEN", "")
    if len(token) < 16 or not secrets.compare_digest(
        request.headers.get("authorization", "").encode(), ("Bearer " + token).encode()
    ):
        return JSONResponse({"detail": "Unauthorized"}, 401)
    if not os.getenv("DATABASE_URL") and request.url.path != "/api/evaluation":
        return JSONResponse({"detail": "Hosted CRM is not configured"}, 503)
    if request.method == "POST" and not scheduler:
        size = 0
        async for part in request.stream():
            size += len(part)
            if size > 16384:
                return JSONResponse({"detail": "Payload too large"}, 413)
            if size == len(part):
                body = part
            else:
                body += part
        request._body = body
        now = time.time()
        while calls and calls[0] < now - 3600:
            calls.popleft()
        if (
            len(calls) >= int(os.getenv("HOURLY_LIMIT", "100"))
            or sum(x > now - 60 for x in calls) >= 20
        ):
            return JSONResponse({"detail": "Usage limit reached"}, 429)
        calls.append(now)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("ORIGIN", "http://localhost:3000")],
    allow_methods=["POST", "GET"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.post("/api/internal/process-jobs")
def scheduled():
    return process_pending_jobs()


def finish(result):
    if os.getenv("SERVERLESS") == "1" and not result.get("duplicate"):
        try:
            result["batch"] = process_pending_jobs(limit=2)
        except psycopg.Error:
            result["queued"] = True
    return result


@app.post("/api/webhooks/{source}")
def submit(source: Literal["instagram", "website"], event: Event):
    with tx() as c:
        result = capture(c, source, event)
    return finish(result)


@app.post("/api/reply/{lead}")
def reply(lead: str, event: Event):
    with tx() as c:
        if not get(c, "leads", lead):
            raise HTTPException(404)
        result = capture(
            c,
            "reply",
            Event(
                kind="reply",
                message=event.message,
                event_id=event.event_id,
                source_id=lead,
            ),
            lead,
        )
    return finish(result)


@app.get("/api/dashboard")
def dashboard():
    with tx() as c:
        return dict(
            mode=os.getenv("MODE", "fixture"),
            **{
                t: rows(c, t)
                for t in "leads lead_events qualifications lead_scores messages bookings activities human_reviews workflow_runs workflow_jobs outbox error_queue human_feedback".split()
            },
        )


@app.get("/api/evaluation")
def evaluation():
    path = root / "evaluation/results/comparison.json"
    return json.loads(path.read_text()) if path.exists() else {}


@app.post("/api/review/{key}/{action}")
def review(key: str, action: Literal["accept", "resolve"], body: dict[str, str]):
    with tx() as c:
        r = c.execute("select * from human_reviews where id=%s", (key,)).fetchone()
        if not r or r["data"]["state"] == "resolved":
            raise HTTPException(409)
        l, d = r["lead"], r["data"]
        d.update(
            state="accepted" if action == "accept" else "resolved", owner="Operator"
        )
        lead = get(c, "leads", l)
        lead["owner"] = "Operator"
        put(c, "leads", l, lead)
        put(c, "human_reviews", l, d, key)
        put(
            c,
            "human_feedback",
            l,
            dict(action=action, note=body.get("note", ""), review=key),
        )
        if (
            action == "resolve"
            and lead["status"] == "HANDED_OVER"
            and all(
                x["data"]["state"] == "resolved" for x in rows(c, "human_reviews", l)
            )
        ):
            transition(c, l, lead, "CLOSED", "agent")
        return d


def replay(c, key):
    r = c.execute("select * from error_queue where id=%s", (key,)).fetchone()
    if not r or r["data"]["state"] != "failed":
        raise HTTPException(409)
    j, l = r["data"], r["lead"]
    d = get(c, "leads", l)
    if d["status"] != "ERROR" or "resume" not in j:
        raise HTTPException(409)
    transition(c, l, d, j["resume"], "retry")
    j["state"] = "replayed"
    put(c, "error_queue", l, j, key)
    job = get(c, j["table"], j["key"])
    job.update(state="pending", attempt=0, due=0)
    put(c, j["table"], l, job, j["key"])
    return j


@app.post("/api/retry/{key}")
def retry(key: str):
    with tx() as c:
        result = replay(c, key)
    return finish(result)
