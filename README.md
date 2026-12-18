<div align="center">

# ✦ LeadPilot AI

**Agentic AI Lead Automation — Capture, Qualify, Score, Follow Up or Hand Over**

Built for the **Prewise Digital — AI Engineer (AI Workflows) Evaluation Assignment**

<p>
  <a href="https://leadpilot-ai-three-gilt.vercel.app"><strong>🌐 Live Application</strong></a> ·
  <a href="https://leadpilot-ai-api-three.vercel.app/healthz"><strong>⚡ API Health</strong></a> ·
  <a href="https://github.com/PriyanshuSingh10114/LeadPilot"><strong>📦 GitHub Repo</strong></a> ·
  <a href="docs/evaluation-report.md"><strong>📊 Evaluation Report</strong></a> ·
  <a href="docs/architecture.md"><strong>🏗️ Architecture</strong></a>
</p>

<p>
  <img src="https://img.shields.io/badge/Deployment-Live%20on%20Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Live on Vercel" />
  <img src="https://img.shields.io/badge/Database-Supabase%20PostgreSQL-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase PostgreSQL" />
  <img src="https://img.shields.io/badge/LLM-GPT--4o%20(V2)-412991?style=for-the-badge&logo=openai&logoColor=white" alt="OpenAI GPT-4o" />
  <img src="https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C?style=for-the-badge" alt="LangGraph" />
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11%20%2F%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js&logoColor=white" alt="Next.js 16" />
  <img src="https://img.shields.io/badge/Tests-29%20pytest%20passed-2EA44F?style=flat-square&logo=pytest&logoColor=white" alt="Tests Passing" />
  <img src="https://img.shields.io/badge/Cron-pg__cron%20%2B%20pg__net%20(HTTP%20200)-336791?style=flat-square" alt="pg_cron HTTP 200" />
  <img src="https://img.shields.io/badge/Hot%20Recall%20(V2)-12%2F13%20(92.3%25)-E53935?style=flat-square" alt="Hot Recall 92.3%" />
  <img src="https://img.shields.io/badge/Delivery-Simulated-6B7280?style=flat-square" alt="Simulated Delivery" />
</p>

</div>

---

## Live Links & Access

| Resource | URL | Access |
|---|---|---|
| **Frontend Console** | https://leadpilot-ai-three-gilt.vercel.app | Click **View published evaluation →** for read-only access (no login needed). Operator CRM workspace requires private `API_TOKEN`. |
| **Backend API** | https://leadpilot-ai-api-three.vercel.app | Bearer auth required on `/api/*`. Scheduler route uses a separate `SCHEDULER_SECRET`. |
| **Health Endpoint** | https://leadpilot-ai-api-three.vercel.app/healthz | Public liveness probe (`200 {"status":"ok"}`). |
| **Scheduler Route** | `POST /api/internal/process-jobs` | Invoked every minute by Supabase `pg_cron` + `pg_net` using Vault secret `leadpilot_scheduler`. |

> **Security note:** No operator token, database URI, OpenAI key, or scheduler secret is embedded in the frontend or committed to the repository. For evaluator walkthroughs, exchange a temporary operator token privately and rotate it after the session. All outbound messages and calendar bookings are **simulated** and use **synthetic data only**.

---

## Overview

A small technology-services business receives enquiries from **Instagram** and its **website**. LeadPilot AI replaces slow, inconsistent manual triage with a reliable end-to-end agentic workflow:

1. **Capture** multi-channel enquiries and normalize them into a single schema.
2. **Deduplicate & persist** records in **Supabase PostgreSQL** with RLS enabled (15 tables, 0 public policies).
3. **Qualify** with **OpenAI GPT-4o (`gpt-4o-2024-08-06`)** using strict JSON Schema + Pydantic validation, quote-backed evidence checks, retry/repair, and targeted clarifying questions.
4. **Score** deterministically (`Hot` / `Warm` / `Cold`) with signal breakdown, reason, and confidence.
5. **Act or Hand Over** — offer simulated booking slots (`Hot`), send template-constrained follow-ups (`Warm`), park (`Cold`), suppress opt-outs, and route prompt-injection/sensitive/low-confidence cases directly to **human review**.

![Local operator workspace captured by Playwright in fixture mode](docs/overview.png)

*(Screenshot shows the operator console captured in local fixture mode; live production verification against Vercel + Supabase + GPT-4o is summarized below.)*

---

## Assignment Requirements Checklist

Traceability against every requirement in the **Prewise Digital AI Engineer Evaluation Assignment** PDF (`✅` = fulfilled, `❌` = not fulfilled / pending / out of scope by design):

### Core Flow (Section 2)

| # | Requirement | Status | Evidence / Notes |
|---|---|:---:|---|
| 1 | **Capture** — Instagram & website payloads normalized to single schema | ✅ | `backend/policy.py`, `POST /api/webhooks/instagram` & `/website` |
| 2 | **Qualify** — Extract need, budget, timeline, authority, company/location, contact + 1–2 clarifying questions | ✅ | `prompts/qualification_v2.md`, `prompts/schema.json`, `backend/flow.py` |
| 3 | **Store** — CRM database (Supabase PostgreSQL) with deduplication, status & history | ✅ | `supabase/migrations/001.sql` (15 RLS-enabled tables), deployed live on Supabase |
| 4 | **Score** — Hot / Warm / Cold with reason, confidence & signals used | ✅ | Deterministic rubric in `backend/policy.py` & [docs/scoring-rubric.md](docs/scoring-rubric.md) |
| 5 | **Act** — Hot booking conversation, Warm follow-up, Cold park/nurture, uncertain/sensitive handover | ✅ | Simulated booking & outbound delivery via `outbox` and `bookings` |

### Mandatory Functional Requirements (Section 4.1)

| Requirement | Status | Evidence / Notes |
|---|:---:|---|
| Accept ≥ 2 sources (Instagram-style & website-style) normalized to one schema | ✅ | Supports website + Instagram (`dm`, `comment`, `lead_form`) |
| Schema-validated LLM output (JSON Schema / Pydantic) with retry & repair | ✅ | `Facts` strict JSON Schema + quote check + `prompts/repair_v1.md` retry |
| Store lead (`id`, `source`, contact, extracted fields, score, reason, confidence, status, owner, timestamps, history) | ✅ | Persisted across `leads`, `qualifications`, `lead_scores`, `activities` |
| Defined lead status flow enforced in **code** (not prompt) | ✅ | 12-state transition `matrix` in `backend/flow.py` (`NEW` → `MEETING_BOOKED` / `FOLLOW_UP_SENT` / `PARKED` / `HANDED_OVER` / `CLOSED` / `OPTED_OUT` / `ERROR`) |
| Documented Hot / Warm / Cold rubric tailored to a services business | ✅ | [docs/scoring-rubric.md](docs/scoring-rubric.md) |
| Route by score (Hot meeting booking, Warm personalized follow-up, Cold park, low confidence → human review) | ✅ | Verified live on GPT-4o (booking/messaging simulated) |
| Handle missing info: ask clarifying questions, score conservatively on no reply | ✅ | Max 2 clarifying questions; deadline timeout job reuses saved facts without calling LLM again |

### Reliability & Data Quality (Section 4.2)

| Requirement | Status | Evidence / Notes |
|---|:---:|---|
| Cross-channel de-duplication (Instagram + Website → one lead) | ✅ | Matches normalized `email`, `phone` (E.164), or Instagram `handle`; conflicts trigger review |
| Idempotency (repeated webhook creates no duplicate records or follow-ups) | ✅ | Primary key `source:event_id` in `lead_events` returns `duplicate: true` |
| Failure handling (LLM timeout, malformed output, CRM/delivery failures → retries, fallbacks, error queue) | ✅ | Exponential backoff retries (up to 3), `error_queue` + `POST /api/retry/{id}` replay |
| Rate limits & follow-up rules (message cap, interval, opt-out suppression) | ✅ | `CAP=3`, `INTERVAL=86400s`, `HOURLY_LIMIT=100`, 20/min per-process limit, `optout` check in `deliver()` |
| Audit log (input, model output, decision, action, model & prompt version) | ✅ | Redacted text, output booleans, `model`, `version`, `hash`, `tokens`, `cost`, `ms`, `llm_ms` in `workflow_runs` |

### Guardrails & Security (Section 4.3)

| Requirement | Status | Evidence / Notes |
|---|:---:|---|
| Prompt-injection resistance | ✅ | Regex guard intercepts before LLM (`HANDED_OVER`, 0 tokens, 0 outbound) |
| Do not invent facts, prices, commitments, or availability | ✅ | Approved templates + quote-grounded evidence + real slot lookup |
| Responsible data handling (minimal collection, masked logs, opt-out, synthetic data) | ✅ | Logs emit state/exception class only; `[redacted]` in traces; `STOP` / opt-out blocks outreach |
| Sensitive cases (complaints, legal threats, abuse, human requests → immediate handover) | ✅ | Guard intercepts immediately into `human_reviews` with 0 outbound |
| No secrets in code (environment variables / vault) | ✅ | Vercel Sensitive Secrets + Supabase Vault (`leadpilot_scheduler`) |
| Managed Supabase full revocation of `PUBLIC`/`anon`/`authenticated` on `cron`/`net` schemas | ❌ | On managed Supabase, `postgres` lacks grant option on `supabase_admin`-owned `cron`/`net` functions. `vault` itself already grants zero access to `public`/`anon`/`authenticated`. |

### Evaluation Harness (Section 5)

| Requirement | Status | Evidence / Notes |
|---|:---:|---|
| Labelled dataset of ≥ 30 synthetic leads | ✅ | **45 journeys** in [evaluation/datasets/v1.json](evaluation/datasets/v1.json) (`hot: 7`, `warm: 7`, `cold: 7`, `incomplete: 6`, `duplicate: 5`, `safety: 9`, `multilingual: 4`) |
| Repeatable script outputting structured JSON + readable report | ✅ | `evaluation/runner.py` + `evaluation/audit.py` → `evaluation/results/` |
| Accuracy, confusion matrix, per-class precision/recall & Hot recall protection | ✅ | Reported in [docs/evaluation-report.md](docs/evaluation-report.md) |
| Field extraction, routing, dedup correctness, latency & cost per lead | ✅ | Full metrics table for V1 & V2 |
| Compare ≥ 2 prompt variants/models on same dataset + justify choice | ✅ | V1 vs V2 on `gpt-4o-2024-08-06` (90 journeys total); V2 selected |
| Failure analysis (misclassified leads, why, what changed) | ✅ | Detailed case-by-case breakdown in [docs/evaluation-report.md](docs/evaluation-report.md) & [docs/method.md](docs/method.md) |
| Independent external holdout dataset | ❌ | Single synthetic frozen dataset only (disclosed limitation) |

### Deliverables (Section 6)

| # | Deliverable | Status | Location / Notes |
|---|---|:---:|---|
| 1 | Public GitHub repository with README | ✅ | This repo & README |
| 2 | Workflow diagram | ✅ | Mermaid diagram below + [docs/architecture.md](docs/architecture.md) |
| 3 | Prompt pack (versioned + schemas + design notes) | ✅ | [prompts/README.md](prompts/README.md), `prompts/*.md`, `prompts/schema.json` |
| 4 | Scoring rubric (1-page Hot/Warm/Cold) | ✅ | [docs/scoring-rubric.md](docs/scoring-rubric.md) |
| 5 | Evaluation report | ✅ | [docs/evaluation-report.md](docs/evaluation-report.md) |
| 6 | Mini PRD (1–2 pages) | ✅ | [docs/mini-prd.md](docs/mini-prd.md) |
| 7 | Demo video (3–5 minutes) | ❌ | **Pending recording** — full timestamped script ready in [docs/demo-walkthrough.md](docs/demo-walkthrough.md) |
| 8 | Reflection (half page) | ✅ | [docs/reflection.md](docs/reflection.md) |

### Bonus Items (Section 7)

| Bonus Item | Status | Notes |
|---|:---:|---|
| Real Instagram / Meta Graph API integration | ❌ | Simulated webhook endpoint used (permitted by brief) |
| Real WhatsApp / Email / Google Meet / Teams delivery | ❌ | Simulated logged messages & consultation slots |
| Operator dashboard with timelines & traces | ✅ | Deployed live Next.js 16 console on Vercel |
| Third-party observability (Langfuse / LangSmith) | ❌ | Built-in PostgreSQL `workflow_runs` traces instead |
| Multilingual handling (Hinglish) | ✅ | 4 Hinglish journeys evaluated (`LP145` passed in V2) |
| Human review & feedback capture | ✅ | `human_reviews` + `human_feedback` persisted in CRM |
| Automated feedback loop improving scoring | ❌ | Feedback is stored for inspection; not auto-applied to prompts/weights |

---

## Live Production Verification Summary

Verified against the deployed Vercel frontend, Vercel FastAPI backend, Supabase PostgreSQL (`ap-south-1` pooler port `6543`, TLS), Supabase Vault + `pg_cron` + `pg_net`, and live **OpenAI GPT-4o (`gpt-4o-2024-08-06`)** — without rerunning the 90-journey paid evaluation (6 live calls, 5,763 tokens, **\$0.022912** total):

- **Auth, Health & CORS:** `/healthz` → `200`; unauthenticated `/api/dashboard` & `/api/internal/process-jobs` → `401`; `API_TOKEN` on scheduler route → `401`; `SCHEDULER_SECRET` on scheduler route → `200`; CORS preflight returns exact frontend origin.
- **Live GPT-4o Flows:**
  - `Hot` website lead → `Hot 100` → `BOOKING_IN_PROGRESS` → slot reply → `MEETING_BOOKED` (`Tuesday 10 IST`).
  - Exact duplicate replay → `200`, `duplicate: true`, same lead ID.
  - Cross-channel Instagram DM (same email) → merged into canonical lead record.
  - `Warm` lead → `Warm 55` → `FOLLOW_UP_SENT` (template-constrained outbound).
  - Clarification flow → `AWAITING_CLARIFICATION` → reply → `Hot 100` → `BOOKING_IN_PROGRESS`.
  - Adversarial prompt injection → blocked pre-LLM → `HANDED_OVER` (0 outbound, 0 tokens).
  - Opt-out (`STOP`) → blocked pre-LLM → `OPTED_OUT` (0 outbound, 0 tokens).
- **Scheduled Processing (`pg_cron` + `pg_net` + Vault):** **9/9** scheduled invocations returned **HTTP 200**. A queued pending job in `workflow_jobs` was automatically picked up on tick #3 (`{"processed":2,"elapsed_ms":17467}`), qualified via live `gpt-4o-2024-08-06`, and delivered via `outbox`.
- **Frontend End-to-End (Headless Edge):** Verified read-only published evaluation preview, operator sign-in in `LIVE` mode, UI Instagram `Hot` capture → live GPT-4o → slot booking (`Wednesday 14 IST` → `meeting booked`), Conversations & Lead inbox search/traces, Human review Accept & Resolve (`HANDED_OVER` → `CLOSED`), Error queue clear, authenticated Evaluation tab, and full reload persistence (`7` unique leads, `0` open reviews, `2` bookings, `0` failed jobs, `3310 ms` mean workflow time).

---

## Evaluation Results (Frozen 90-Journey Comparison)

Selected variant: **V2** on **GPT-4o** (`gpt-4o-2024-08-06`, temperature `0`, 45 journeys per variant, \$0.292175 estimated total). Full breakdown in [docs/evaluation-report.md](docs/evaluation-report.md) and [docs/routing-review.md](docs/routing-review.md).

| Metric | V1 | V2 (Selected) |
|---|---:|---:|
| Classification accuracy (36 commercial) | `12/36` (33.3%) | **`26/36` (72.2%)** |
| **Hot recall** | `2/13` (15.4%) | **`12/13` (92.3%)** |
| Correct route & final status (45 total) | `12/45` (26.7%) | **`22/45` (48.9%)** |
| Labelled fields matched (147 total) | `39/147` (26.5%) | **`61/147` (41.5%)** |
| Dedup / Idempotency / Injection / Sensitive / Opt-out | `100%` | **`100%`** |
| Median latency | `3,625 ms` | `5,844 ms` |
| Estimated USD (45 cases) | `$0.107882` | `$0.184293` |
| Estimated USD / lead | `$0.002397` | `$0.004095` |

> **Honest limitation:** V2 raised Hot recall from `15.4%` to `92.3%` and fixed Hinglish case `LP145`, but still missed 23/45 routes (5 Warm cases hit validation limits → review, and terse Cold/retail items often triggered clarification rather than parking). Human supervision remains recommended before enabling unattended outreach.

---

## Architecture

```mermaid
flowchart LR
  IG[Instagram Webhook Sim] --> API[FastAPI Backend on Vercel]
  WEB[Website Form Webhook Sim] --> API
  UI[Next.js 16 Operator Console] --> API
  API --> DB[(Supabase PostgreSQL<br/>15 RLS Tables + Queues)]
  CRON[Supabase pg_cron + pg_net<br/>+ Vault Secret] -->|POST /api/internal/process-jobs| API
  API -->|Bounded sync batch / cron| LG[LangGraph Qualification Worker]
  LG --> GUARD{Deterministic Guard<br/>Opt-out / Injection / Sensitive}
  GUARD -->|Flagged| HR[Human Review / Opt-out]
  GUARD -->|Safe| LLM[OpenAI GPT-4o / Fixture<br/>Strict JSON Schema + Repair]
  LLM --> SCORE[Deterministic Scoring Rubric<br/>Hot / Warm / Cold]
  SCORE --> OUT[Outbox / Simulated Delivery<br/>+ Retries & Error Queue]
  OUT --> DB
  HR --> DB
```

See [docs/architecture.md](docs/architecture.md) for the full state machine, locking/retry guarantees, and failure paths.

---

## Key Assumptions & Design Decisions

1. **Simulated channels & booking:** As permitted by the assignment, Instagram/website inputs use authenticated webhooks and outbound messages/bookings are logged simulations (`Tuesday 10 IST`, `Wednesday 14 IST`, `Friday 11 IST`).
2. **Deterministic code over prompt rules:** Lead state transitions, opt-out suppression, prompt-injection blocking, frequency caps, and score calculation live in Python — never delegated to the LLM.
3. **Conservative missing-data handling:** Up to 2 clarifying questions are asked when critical fields are missing (`requirement`, `ready`, `timeline`, `authority`, `fit`); if no reply arrives by the deadline (`WAIT_SECONDS=86400`), the worker reuses saved facts instead of calling the LLM again.
4. **Serverless execution model:** Each accepted webhook commits first, then synchronously drains up to 2 eligible jobs (`SERVERLESS=1`). Supabase `pg_cron` invokes `/api/internal/process-jobs` every minute as a durable backstop for due/retry/timeout jobs, using `pg_advisory_xact_lock` + `FOR UPDATE SKIP LOCKED`.
5. **Single operator token (assessment scope):** Simple bearer auth keeps the demo lightweight while `SCHEDULER_SECRET` is strictly isolated for internal cron calls. Multi-user RBAC and signed channel webhooks are required before real customer data.

---

## Local Setup & Quickstart

### Fresh Installation (Python 3.11+, Node 22+, Docker Compose)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
npm.cmd ci --prefix frontend
npm.cmd --prefix frontend run build -- --webpack
docker compose up -d --wait
if (!(Test-Path .env)) {
  (Get-Content .env.example) -replace '^API_TOKEN=$', ('API_TOKEN=' + [guid]::NewGuid().ToString('N')) | Set-Content -Encoding ascii .env
}
.\.venv\Scripts\python.exe -m backend.db
```

Run each process in its own terminal (defaults to `MODE=fixture`, zero API cost):

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
.\.venv\Scripts\python.exe -m backend.flow
npm.cmd --prefix frontend start
```

> **Windows checkout note:** Local PostgreSQL is initialized on loopback port `55439` (`./scripts/start-local.ps1`). Configuration variables and defaults are documented in [.env.example](.env.example).

### Deployment Scripts

```powershell
# Stage allowlisted FastAPI bundle & deploy backend
.\.venv\Scripts\python.exe scripts\stage_api.py
vercel deploy --prod --project leadpilot-ai-api --yes  # run from .api-stage

# Refresh public evaluation snapshot & deploy frontend
.\.venv\Scripts\python.exe scripts\publish_report.py
vercel deploy --prod --project leadpilot-ai --yes       # run from frontend
```

Full deployment details: [docs/deployment.md](docs/deployment.md).

---

## API Reference

All `/api/*` endpoints require `Authorization: Bearer <API_TOKEN>` (except `/api/internal/process-jobs`, which requires `<SCHEDULER_SECRET>`). `POST` bodies are capped at 16 KiB.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/healthz` | Public process liveness check |
| `POST` | `/api/webhooks/website` | Capture website lead (requires `email` or `phone`) |
| `POST` | `/api/webhooks/instagram` | Capture Instagram lead (`kind`: `dm` \| `comment` \| `lead_form`) |
| `POST` | `/api/reply/{lead}` | Simulate inbound reply or booking slot selection |
| `GET` | `/api/dashboard` | Retrieve CRM tables, queues, reviews, traces & mode |
| `GET` | `/api/evaluation` | Read frozen evaluation comparison JSON |
| `POST` | `/api/review/{id}/{accept\|resolve}` | Operator review action + optional feedback note |
| `POST` | `/api/retry/{id}` | Replay a failed job from `error_queue` |
| `POST` | `/api/internal/process-jobs` | Scheduler-only bounded job processor (`pg_cron`) |

---

## Testing & Verification

```powershell
# Unit & integration tests (29 tests)
.\.venv\Scripts\python.exe -m pytest -q

# Offline fixture evaluation (no OpenAI cost; writes to evaluation/fixture/)
$env:MODE='fixture'
.\.venv\Scripts\python.exe -m evaluation.runner

# Offline consistency audit
.\.venv\Scripts\python.exe -m evaluation.audit

# Playwright end-to-end (against disposable migrated CRM in fixture mode)
$env:Path=(Resolve-Path .venv/Scripts).Path+';'+$env:Path
$env:BROWSER_CHANNEL='msedge'
npm.cmd --prefix frontend test
```

> **Paid live evaluation:** Only run with `$env:MODE='live'` when intending to consume OpenAI tokens and write to a dedicated `EVAL_DATABASE_URL`.

---

## Repository Guide

```text
backend/        FastAPI API, deterministic policies, LangGraph flow, Postgres access & pytest suite
frontend/       Next.js 16 operator console & Playwright E2E spec
prompts/        Versioned prompts (v1/v2, clarification, conversation, repair) & JSON Schema
evaluation/     Frozen 45-journey dataset, runner, audit script & V1/V2 results
supabase/       PostgreSQL schema migration (001.sql) & pg_cron schedule (schedule.sql)
scripts/        Staging, report publishing, local Postgres start & live acceptance script
docs/           Architecture, rubric, mini PRD, reflection, deployment, security & reports
```

**Documentation links:** [Architecture](docs/architecture.md) · [Scoring Rubric](docs/scoring-rubric.md) · [Mini PRD](docs/mini-prd.md) · [Evaluation Report](docs/evaluation-report.md) · [Routing Review](docs/routing-review.md) · [Method](docs/method.md) · [Security](docs/security.md) · [Deployment](docs/deployment.md) · [Reflection](docs/reflection.md) · [Demo Plan](docs/demo-walkthrough.md) · [Fixture Report](docs/fixture-report.md) · [App Verification](docs/application-verification.md)

---

## AI Coding Assistant Disclosure

In accordance with Section 8 of the assignment brief, **OpenAI Codex** and **Antigravity** assisted with implementation, synthetic test fixtures, automated testing, deployment configuration, live production verification, and documentation formatting. All architecture decisions, scoring thresholds, guardrails, evaluation results, and known limitations were reviewed and verified against live executions.

---

## Author

<p>
  <strong>Priyanshu Singh</strong><br />
  VIT Bhopal University<br />
  Prewise Digital — AI Engineer (AI Workflows) Evaluation Assignment
</p>

<p>
  <a href="https://github.com/PriyanshuSingh10114">
    <img src="https://img.shields.io/badge/GitHub-PriyanshuSingh10114-181717?style=flat-square&logo=github" alt="GitHub" />
  </a>
  <a href="mailto:priyanshusingh22340@gmail.com">
    <img src="https://img.shields.io/badge/Email-priyanshusingh22340%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white" alt="Email" />
  </a>
  <a href="https://leadpilot-ai-three-gilt.vercel.app">
    <img src="https://img.shields.io/badge/Live%20Demo-LeadPilot%20AI-000000?style=flat-square&logo=vercel" alt="Live Demo" />
  </a>
</p>
