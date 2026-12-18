import os, time, random, logging, json
from langgraph.graph import StateGraph, END
from .db import get, put, rows, uid, tx
from .policy import Facts, guard, extract, questions, score

slots = os.getenv("SLOTS", "Tuesday 10 IST,Wednesday 14 IST,Friday 11 IST").split(",")
matrix = {
    "NEW": "QUALIFYING",
    "QUALIFYING": "SCORED",
    "SCORED": "AWAITING_CLARIFICATION BOOKING_IN_PROGRESS FOLLOW_UP_SENT PARKED QUALIFYING",
    "AWAITING_CLARIFICATION": "QUALIFYING",
    "BOOKING_IN_PROGRESS": "MEETING_BOOKED QUALIFYING",
    "PARKED": "QUALIFYING",
    "FOLLOW_UP_SENT": "QUALIFYING",
    "MEETING_BOOKED": "",
    "HANDED_OVER": "CLOSED",
    "CLOSED": "",
    "OPTED_OUT": "",
    "ERROR": "NEW QUALIFYING SCORED AWAITING_CLARIFICATION BOOKING_IN_PROGRESS PARKED FOLLOW_UP_SENT",
}


def transition(c, l, d, target, actor="worker"):
    old = d["status"]
    allowed = target in matrix[old].split() or (
        old != "OPTED_OUT" and target in ("OPTED_OUT", "HANDED_OVER", "ERROR")
    )
    if (
        not allowed
        or (target == "CLOSED") != (actor == "agent")
        or (old == "ERROR" and target in matrix[old].split() and actor != "retry")
    ):
        raise ValueError("invalid transition")
    d["status"] = target
    put(c, "activities", l, dict(previous=old, status=target, actor=actor))
    put(c, "leads", l, d)


def review(c, l, d, reason):
    if d["status"] == "OPTED_OUT":
        return
    if d["status"] != "HANDED_OVER":
        transition(c, l, d, "HANDED_OVER")
    put(
        c,
        "human_reviews",
        l,
        dict(
            reason=reason,
            owner=d["owner"],
            confidence=d.get("confidence"),
            state="pending",
            suggestion="Verify facts and contact permission before responding.",
        ),
    )


def capture(c, source, e, lead=None):
    keys = e.keys(source)
    k = source + ":" + e.event_id
    prior = c.execute("select lead from lead_events where id=%s", (k,)).fetchone()
    if prior:
        if lead and lead != prior["lead"]:
            raise ValueError("event conflict")
        return dict(id=prior["lead"], duplicate=True)
    ids = {
        r["lead"]
        for r in c.execute("select lead from lead_identities where id=any(%s)", (keys,))
    }
    conflict = len(ids) > 1
    l = lead or (next(iter(ids)) if len(ids) == 1 else uid())
    d = get(c, "leads", l) or dict(
        status="NEW", owner="Sales", sources=[], asked=[], optout=False
    )
    if source not in d["sources"]:
        d["sources"].append(source)
    if not conflict:
        d.update(
            e.model_dump(
                exclude_none=True,
                include={
                    "name",
                    "company",
                    "location",
                    "email",
                    "phone",
                    "handle",
                    "consent",
                },
            )
        )
    put(c, "leads", l, d)
    if not conflict:
        for key in keys:
            put(c, "lead_identities", l, {}, key)
    put(c, "lead_events", l, dict(source=source, **e.model_dump()), k)
    put(c, "messages", l, dict(direction="in", text=e.message), k)
    flag = guard(e.message)
    if flag == "optout" and not d["optout"]:
        d["optout"] = True
        transition(c, l, d, "OPTED_OUT")
    elif flag == "sensitive" or conflict:
        review(c, l, d, "identity conflict" if conflict else flag)
    if conflict:
        for other in ids:
            review(c, other, get(c, "leads", other), "conflicting identifiers")
    put(
        c,
        "workflow_jobs",
        l,
        dict(
            state="pending",
            event=k,
            cid=e.correlation_id,
            attempt=0,
            due=0,
            redundant=not lead
            and any(
                r["id"] != k and r["data"]["message"] == e.message
                for r in rows(c, "lead_events", l)
            ),
        ),
        k,
    )
    return dict(id=l, duplicate=False, correlation=e.correlation_id)


def process(c, l, k, j, now, version, mode, fault):
    d = get(c, "leads", l)
    e = get(c, "lead_events", j["event"])
    tr = dict(
        event=j["event"],
        cid=j["cid"],
        nodes=["capture", "normalize", "deduplicate"],
        attempt=j["attempt"],
        input="[redacted]",
        model=None,
        version=version,
    )
    start = time.monotonic()

    def safety(s):
        status = d["status"]
        if j.get("redundant") or status == "ERROR":
            return {"next": "audit"}
        if status in ("HANDED_OVER", "OPTED_OUT", "CLOSED", "MEETING_BOOKED"):
            return {"next": "audit"}
        if j.get("timeout") and (
            status != "AWAITING_CLARIFICATION" or d.get("deadline") != j["deadline"]
        ):
            return {"next": "audit"}
        if status == "BOOKING_IN_PROGRESS" and e["kind"] == "reply":
            return {"next": "book"}
        transition(c, l, d, "QUALIFYING", "retry" if status == "ERROR" else "worker")
        return {"next": "qualify"}

    def qualify(s):
        if j.get("timeout"):
            # A deadline adds no lead evidence. Reuse the facts behind this question.
            saved = get(c, "qualifications", j["event"])
            tr["reused_qualification"] = j["event"]
            return {"facts": Facts.model_validate(saved) if saved else None}
        history = "\n".join(r["data"]["message"] for r in rows(c, "lead_events", l))
        if mode == "live":
            history = "\n".join(
                (
                    ("Question about " + r["data"]["asked_field"])
                    if r["data"].get("asked_field")
                    else "Lead: " + r["data"]["text"]
                )
                for r in rows(c, "messages", l)
                if r["data"]["direction"] == "in" or r["data"].get("asked_field")
            )
        if fault == "timeout":
            raise TimeoutError()
        f = (
            extract(history[-12000:], version, tr, mode)
            if fault != "malformed"
            else None
        )
        return {"facts": f}

    def validate(s):
        if s["facts"] is None:
            tr["validation"] = "rejected"
            tr["prior_score_only"] = "grade" in d
            review(c, l, d, "invalid extraction")
            return {"next": "audit"}
        return {"next": "store"}

    def store(s):
        put(c, "qualifications", l, s["facts"].model_dump(), k)
        if fault == "crm":
            raise ConnectionError()
        return {}

    def scoring(s):
        result = score(s["facts"], any(d.get(a) for a in ("phone", "email", "handle")))
        d.update(result)
        put(c, "lead_scores", l, result, k)
        tr.update(result)
        tr["output"] = {
            a: getattr(s["facts"], a)
            for a in ("ready", "fit", "authority", "urgent", "sensitive", "ambiguous")
        }
        transition(c, l, d, "SCORED")
        return {}

    def route(s):
        f = s["facts"]
        missing = [a for a in d["missing"] if a not in d["asked"]]
        if f.sensitive:
            return {"action": "sensitive"}
        if (
            f.fit is not False
            and missing
            and len(d["asked"]) < 2
            and not j.get("timeout")
        ):
            # Establish scope before asking commercial questions.
            a = "fit" if "fit" in missing and f.requirement else missing[0]
            d["asked"].append(a)
            return {"action": "clarify", "body": questions[a]}
        if d["confidence"] < 0.75 or f.fit is None:
            return {"action": "uncertain"}
        if d["grade"] == "Hot":
            available = [a for a in slots if not get(c, "bookings", a)]
            if not available:
                return {"action": "no slots"}
            d["offers"] = available
            return {
                "action": "invite",
                "body": "Choose a simulated consultation by replying with one slot: "
                + " / ".join(available),
            }
        if d["grade"] == "Warm":
            topic = next(
                (
                    x
                    for x in [
                        "website",
                        "mobile app",
                        "chatbot",
                        "dashboard",
                        "software",
                        "crm",
                        "app",
                    ]
                    if x in (f.requirement or "").lower()
                ),
                "technology",
            )
            return {
                "action": "follow",
                "body": f"Thanks for your {topic} enquiry. Would you like to discuss the scope with our team?",
            }
        return {"action": "park"}

    def act(s):
        a = s["action"]
        if a == "park":
            transition(c, l, d, "PARKED")
        elif "body" in s:
            put(c, "leads", l, d)
            put(
                c,
                "outbox",
                l,
                dict(
                    state="pending",
                    action=a,
                    text=s["body"],
                    cid=j["cid"],
                    due=0,
                    attempt=0,
                ),
                k,
            )
        else:
            review(c, l, d, a)
        return {}

    def book(s):
        slot = e["message"]
        if slot not in d["offers"] or get(c, "bookings", slot):
            review(c, l, d, "invalid or occupied slot")
        else:
            put(c, "bookings", l, dict(status="simulated", slot=slot), slot)
            transition(c, l, d, "MEETING_BOOKED")
        return {}

    def audit(s):
        tr.update(
            action=s.get("action", d["status"]),
            status=d["status"],
            ms=round((time.monotonic() - start) * 1000),
        )
        put(c, "workflow_runs", l, tr, k)
        return {}

    g = StateGraph(dict)

    def wrap(fn):
        def run(s):
            tr["nodes"].append(fn.__name__)
            return {**s, **fn(s)}

        return run

    for fn in (safety, qualify, validate, store, scoring, route, act, book, audit):
        g.add_node(fn.__name__, wrap(fn))
    g.set_entry_point("safety")
    for name in ["safety", "validate"]:
        g.add_conditional_edges(name, lambda s: s["next"])
    for a, b in [
        ("qualify", "validate"),
        ("store", "scoring"),
        ("scoring", "route"),
        ("route", "act"),
        ("act", "audit"),
        ("book", "audit"),
        ("audit", END),
    ]:
        g.add_edge(a, b)
    g.compile().invoke({})


def deliver(c, l, k, j, now, fault):
    d = get(c, "leads", l)
    a = j["action"]
    if d["optout"] or d["status"] != "SCORED":
        return "suppressed"
    sent = [
        r["data"]
        for r in rows(c, "messages", l)
        if r["data"]["direction"] == "out" and now - r["data"]["at"] < 604800
    ]
    if (
        d.get("consent") is False
        or (a == "follow" and not d.get("consent"))
        or len(sent) >= int(os.getenv("CAP", "3"))
        or (
            a == "follow"
            and any(
                r.get("action") == "follow"
                and now - r["at"] < float(os.getenv("INTERVAL", "86400"))
                for r in sent
            )
        )
    ):
        review(c, l, d, "consent or frequency restriction")
        return "suppressed"
    if fault == "delivery":
        raise TimeoutError()
    put(
        c,
        "messages",
        l,
        dict(
            direction="out",
            action=a,
            text=j["text"],
            at=now,
            status="simulated",
            asked_field=d["asked"][-1] if a == "clarify" else None,
        ),
        "send:" + k,
    )
    d["last_contact"] = now
    if a == "clarify":
        d["deadline"] = now + float(os.getenv("WAIT_SECONDS", "86400"))
        put(
            c,
            "workflow_jobs",
            l,
            dict(
                state="pending",
                event=k,
                cid=j["cid"],
                attempt=0,
                due=d["deadline"],
                deadline=d["deadline"],
                timeout=True,
            ),
            "timeout:" + k,
        )
    transition(
        c,
        l,
        d,
        dict(
            clarify="AWAITING_CLARIFICATION",
            invite="BOOKING_IN_PROGRESS",
            follow="FOLLOW_UP_SENT",
        )[a],
    )
    put(c, "conversations", l, dict(status=d["status"], asked=d["asked"]), l)
    return "sent"


def tick(c, now=None, version="v2", mode="fixture", fault=None):
    now = now or time.time()
    for t in ("outbox", "workflow_jobs"):
        r = c.execute(
            f"select * from {t} where data->>'state'='pending' and (data->>'due')::float<=%s order by created limit 1 for update skip locked",
            (now,),
        ).fetchone()
        if not r:
            continue
        j, l, k = r["data"], r["lead"], r["id"]
        j["attempt"] += 1
        try:
            with c.transaction():
                if t == "outbox":
                    j["state"] = deliver(c, l, k, j, now, fault)
                    tr = get(c, "workflow_runs", k)
                    tr.update(
                        delivery=j["state"],
                        status=get(c, "leads", l)["status"],
                        delivery_attempts=j["attempt"],
                    )
                    put(c, "workflow_runs", l, tr, k)
                else:
                    process(c, l, k, j, now, version, mode, fault)
                    j["state"] = "done"
        except Exception as ex:
            j.update(
                error=type(ex).__name__, due=now + 2 ** j["attempt"] + random.random()
            )
            if j["attempt"] >= 3 or isinstance(ex, ValueError):
                j["state"] = "failed"
                put(c, "error_queue", l, dict(table=t, key=k, **j), t + k)
                d = get(c, "leads", l)
                if d["status"] not in (
                    "OPTED_OUT",
                    "HANDED_OVER",
                    "CLOSED",
                    "MEETING_BOOKED",
                ):
                    j["resume"] = d["status"]
                    put(c, "error_queue", l, dict(table=t, key=k, **j), t + k)
                    transition(c, l, d, "ERROR")
        put(c, t, l, j, k)
        logging.warning(
            json.dumps(
                dict(
                    job=t, state=j["state"], attempt=j["attempt"], error=j.get("error")
                )
            )
        )
        return True
    return False


def process_pending_jobs(limit=4, budget=45):
    """Each locked claim ends at commit or is released on rollback/disconnect."""
    started = time.monotonic()
    processed = 0
    while processed < min(limit, 6) and time.monotonic() - started < min(budget, 60):
        with tx() as c:
            if not tick(
                c, version=os.getenv("PROMPT", "v2"), mode=os.getenv("MODE", "fixture")
            ):
                break
        processed += 1
    return {
        "processed": processed,
        "elapsed_ms": round((time.monotonic() - started) * 1000),
    }


if __name__ == "__main__":
    while True:
        try:
            with tx() as c:
                busy = tick(
                    c,
                    version=os.getenv("PROMPT", "v2"),
                    mode=os.getenv("MODE", "fixture"),
                )
            if not busy:
                time.sleep(0.5)
        except Exception as ex:
            logging.error(type(ex).__name__)
            time.sleep(3)
