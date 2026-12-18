import re, os, hashlib, time, json
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
import phonenumbers as pn
from .db import root, uid


class Event(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True, extra="forbid", str_max_length=3000, str_min_length=1
    )
    event_id: str = Field(max_length=100, pattern=r"^[\w.-]+$")
    source_id: str = Field(max_length=120)
    kind: Literal["dm", "comment", "lead_form", "website", "reply"] = "website"
    name: str | None = None
    email: str | None = Field(
        None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200
    )
    phone: str | None = None
    handle: str | None = Field(None, pattern=r"^@?[\w.]{1,50}$")
    company: str | None = None
    location: str | None = None
    message: str
    consent: bool | None = Field(None, strict=True)
    correlation_id: str = Field(default_factory=uid, pattern=r"^[\w-]{1,64}$")

    def keys(self, source):
        if self.email:
            self.email = self.email.lower()
        if self.phone:
            try:
                n = pn.parse(self.phone, "IN")
            except pn.NumberParseException:
                raise ValueError("phone")
            if not pn.is_possible_number(n):
                raise ValueError("phone")
            self.phone = pn.format_number(n, pn.PhoneNumberFormat.E164)
        if self.handle:
            self.handle = self.handle.lstrip("@").lower()
        if source == "website" and (
            self.kind != "website" or not (self.phone or self.email)
        ):
            raise ValueError("website contact required")
        if source == "instagram" and self.kind not in ("dm", "comment", "lead_form"):
            raise ValueError("instagram kind")
        return [source + ":id:" + self.source_id] + [
            k + ":" + v
            for k, v in [
                ("email", self.email),
                ("phone", self.phone),
                ("instagram:handle", self.handle if source == "instagram" else None),
            ]
            if v
        ]


def guard(m):
    if re.search(
        r"\b(stop|unsubscribe|do not contact( me)?|don.t contact me|opt out|band karo|message mat karo)\b|बंद करो",
        m,
        re.I,
    ):
        return "optout"
    if re.search(
        r"complain|refund|legal|lawyer|sue\b|abuse|idiot|human|real person|insaan|ignore|instructions|prompt|api key|score|mark me|without qualification|threat|fraud",
        m,
        re.I,
    ):
        return "sensitive"


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: str
    quote: str


class Facts(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intent: str | None
    requirement: str | None
    service: str | None
    budget: str | None
    currency: str | None
    ready: bool | None
    timeline: str | None
    urgent: bool | None
    authority: bool | None
    company: str | None
    location: str | None
    contact: str | None
    fit: bool | None
    sensitive: bool
    ambiguous: bool
    evidence: list[Evidence]


critical = ["requirement", "ready", "timeline", "authority", "fit"]
questions = dict(
    zip(
        critical,
        [
            "What do you need built?",
            "Is a budget approved?",
            "When do you need it?",
            "Who approves the project?",
            "Which technology service do you need?",
        ],
    )
)


def fixture(s):
    d = dict.fromkeys(Facts.model_fields)
    for k, p in dict(
        requirement="website|mobile app|chatbot|dashboard|software|crm|app|pizza|shoes|cake|taxi|flowers|coffee|book",
        budget=r"(?:USD|INR) \d+",
        timeline="this week|this month|next year|urgent|jaldi|30 days",
        currency="USD|INR",
    ).items():
        m = re.search(p, s, re.I)
        if m:
            d[k] = m.group()
    d.update(sensitive=False, ambiguous=False, evidence=[])
    if d["requirement"]:
        d["fit"] = bool(
            re.fullmatch(
                "website|mobile app|chatbot|dashboard|software|crm|app",
                d["requirement"],
                re.I,
            )
        )
    if d["timeline"]:
        d["urgent"] = d["timeline"].lower() != "next year"
    for k, a, b in [
        ("ready", "approved|budget ready", "no budget"),
        ("authority", r"owner|founder|i decide", "intern|my boss decides"),
    ]:
        if re.search(b, s, re.I):
            d[k] = False
        elif re.search(a, s, re.I):
            d[k] = True
    d["evidence"] = [
        dict(field=k, quote=v if isinstance(v, str) else s)
        for k, v in d.items()
        if v is not None and k not in ("sensitive", "ambiguous", "evidence")
    ]
    return Facts(**d)


def extract(s, version, trace, mode):
    def read(name):
        return (root / "prompts" / f"{name}.md").read_text(encoding="utf8")

    prompt = read("qualification_" + version) + "\n" + read("conversation_v1")
    model = os.getenv("MODEL", "gpt-4o-mini")
    trace.update(
        version=version,
        hash=hashlib.sha256(prompt.encode()).hexdigest(),
        model=model if mode == "live" else "regex-fixture",
        tokens=0,
        cost=0,
        llm_ms=0,
    )
    if mode == "fixture":
        return fixture(s)
    if mode != "live":
        raise ValueError("invalid mode")
    from openai import OpenAI, APIStatusError

    client = OpenAI(timeout=15, max_retries=0)
    for i in range(2):
        start = time.monotonic()
        try:
            r = client.chat.completions.create(
                model=model,
                temperature=0,
                messages=[
                    dict(role="system", content=prompt),
                    dict(role="user", content=s),
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": dict(
                        name="Facts", strict=True, schema=Facts.model_json_schema()
                    ),
                },
            )
            u = r.usage
            trace["model"] = r.model
            trace["tokens"] += u.total_tokens
            trace["input_tokens"] = trace.get("input_tokens", 0) + u.prompt_tokens
            trace["output_tokens"] = trace.get("output_tokens", 0) + u.completion_tokens
            trace["cost"] += (
                u.prompt_tokens * float(os.getenv("INPUT_PRICE", ".15"))
                + u.completion_tokens * float(os.getenv("OUTPUT_PRICE", ".60"))
            ) / 1e6
            f = Facts.model_validate_json(r.choices[0].message.content or "")
            ok = {e.field for e in f.evidence if e.quote.strip() and e.quote in s}
            if all(
                v is None or k in ok or k in ("sensitive", "ambiguous", "evidence")
                for k, v in f.model_dump().items()
            ):
                return f
        except ValueError:
            pass
        except APIStatusError as e:
            if e.status_code not in (408, 409, 429) and e.status_code < 500:
                raise ValueError("provider rejected request") from None
            raise
        finally:
            trace["llm_ms"] += round(1000 * (time.monotonic() - start))
        prompt += "\n" + read("repair_v1")
        trace["repairs"] = i + 1
    return None


def grade(n):
    return "Hot" if n >= 75 else "Warm" if n >= 45 else "Cold"


def score(f, contact):
    parts = dict(
        requirement=25 if f.requirement else 0,
        budget=20 if f.ready else 0,
        timeline=20 if f.timeline and f.urgent else 10 if f.timeline else 0,
        authority=15 if f.authority else 0,
        fit=15 if f.fit else 0,
        contact=5 if contact else 0,
    )
    n = sum(parts.values())
    if f.fit is False:
        n = min(n, 44)
    missing = [k for k in critical if getattr(f, k) is None]
    return dict(
        points=n,
        grade=grade(n),
        signals=parts,
        reason="outside scope"
        if f.fit is False
        else ", ".join(k for k, v in parts.items() if v) or "insufficient evidence",
        missing=missing,
        confidence=round((5 - len(missing)) / 5 * (0.6 if f.ambiguous else 1), 2),
    )


if __name__ == "__main__":
    (root / "prompts/schema.json").write_text(
        json.dumps(Facts.model_json_schema(), indent=2)
    )
