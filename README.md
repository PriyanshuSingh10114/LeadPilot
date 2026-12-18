# LeadPilot AI

**[Open the published evaluation](https://leadpilot-ai-three-gilt.vercel.app)** and choose **View published evaluation**. The read-only report covers 90 live GPT-4o journeys. The [FastAPI health endpoint](https://leadpilot-ai-api-three.vercel.app/healthz) is live. Hosted CRM, operator sign-in and unattended processing remain pending. See [deployment and verification](docs/deployment.md).

Priyanshu Singh · VIT Bhopal University · Prewise Digital AI Workflows assessment

![Python](https://img.shields.io/badge/Python-3.11-22577a) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-CRM-336791) ![Next.js](https://img.shields.io/badge/Next.js-16-black)

LeadPilot collects synthetic website and Instagram enquiries, records qualification evidence and lets sales operators inspect decisions, resolve reviews and replay failed work. All messaging and scheduling are simulations. The public deployment provides read-only evaluation access. Demo video pending recording.

![Local operator workspace captured by Playwright in fixture mode](docs/overview.png)

## Live assessment results

[Routing diagnosis and final checks](docs/routing-review.md) · [Four demo inputs and results](docs/demo-check.json) · [Recording plan](docs/demo-walkthrough.md)

**Evaluator access.** The public repository contains the reports and setup instructions. The public report requires no credentials. Hosted operator access is pending database and credential configuration. Use the randomly generated private API_TOKEN from a fresh local setup to sign in. For a shared demonstration, use a separate synthetic instance and exchange its temporary token privately. The current shared credential gives full operator access. Rotate it after the session.

The selected prompt is **V2** on GPT-4o (returned snapshot gpt-4o-2024-08-06). This checkout runs live inference with simulated delivery. Fresh installations default to fixture mode. The screenshot above shows the earlier fixture smoke test.

Metric | V1 | V2
---|---:|---:
Classification | 12/36 | 26/36
Hot recall | 2/13 | 12/13
Correct route and status | 12/45 | 22/45
Labelled fields | 39/147 | 61/147
Estimated USD | 0.1078825 | 0.1842925

V2 improved Hot capture but still missed 23 routes. The frozen comparison produced no completed Warm follow-ups or Cold parking. Separate [application checks](docs/application-verification.md) exercised both paths with more explicit messages. Keep human supervision. Review the [live report](docs/evaluation-report.md) before recording.

## System

```mermaid
flowchart LR
 UI[Next.js console] --> API[FastAPI]
 API --> DB[(PostgreSQL CRM and queues)]
 DB --> W[LangGraph worker]
 W --> E[OpenAI or local fixture]
 E --> W
 W --> DB
 DB --> D[Simulated delivery worker]
 D --> DB
```

[Workflow and reliability](docs/architecture.md) · [Scoring](docs/scoring-rubric.md) · [Safety](docs/security.md) · [Prompt pack](prompts/README.md)

## This Windows checkout

PostgreSQL is initialized on loopback port 55439. After a reboot start it with `./scripts/start-local.ps1`. The ignored root .env has connection details and a random API_TOKEN. Open it privately and enter that token at http://localhost:3000. Run each command in its own terminal at the repository root.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
.\.venv\Scripts\python.exe -m backend.flow
npm.cmd --prefix frontend start
```

Stop each with Ctrl+C. To stop this checkout's database run `./scripts/node_modules/@embedded-postgres/windows-x64/native/bin/pg_ctl.exe -D .pgdata stop`. The Windows binary is a local preview build. Prefer stable PostgreSQL for deployment.

## Fresh installation

Use Python 3.11, Node 22, Docker Compose and PowerShell. The Compose configuration binds two disposable local PostgreSQL endpoints. Default passwords are for private local development only. Run the migration once on an empty CRM.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.lock
npm.cmd ci --prefix frontend
npm.cmd --prefix frontend run build -- --webpack
docker compose up -d --wait
if (!(Test-Path .env)) { (Get-Content .env.example) -replace '^API_TOKEN=$', ('API_TOKEN='+[guid]::NewGuid().ToString('N')) | Set-Content -Encoding ascii .env }
.\.venv\Scripts\python.exe -m backend.db
```

Start the three processes above. For frontend development use `npm.cmd --prefix frontend run dev`. Configuration defaults and units are in [.env.example](.env.example). ORIGIN must match the exact browser origin. Set NEXT_PUBLIC_API to the API base including /api at frontend build time if it differs from http://localhost:8000/api. Keep credentials server-side.

## API

Every /api request needs Authorization Bearer with the operator token. GET /healthz exposes process liveness only. JSON POST bodies are limited to 16 KiB. An accepted capture returns id, duplicate and initially correlation. Poll GET /api/dashboard for completion. GET /api/evaluation reads generated comparison data.

```json
{"event_id":"e01","source_id":"visitor01","email":"demo@example.org","message":"I am the owner. Need a website this week. USD 5000 approved.","consent":true}
```

- POST /api/webhooks/website accepts the example with email or phone. Optional fields include name, company, location and correlation_id.
- POST /api/webhooks/instagram requires kind dm, comment or lead_form. Supply a stable sender source_id and optional handle. This simulator has no Meta verification.
- POST /api/reply/{lead} accepts event_id, source_id and message. Reply with an exact offered slot for simulated booking.
- POST /api/review/{id}/accept or /resolve accepts a JSON object with optional note. POST /api/retry/{id} accepts an empty object. IDs come from the dashboard response.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:MODE='fixture'
.\.venv\Scripts\python.exe -m evaluation.runner
```

For live comparison configure OPENAI_API_KEY privately in .env, check MODEL and per-million INPUT_PRICE and OUTPUT_PRICE, then run the following. This sends synthetic messages to OpenAI and incurs fees. Each run replaces the reports. Never point EVAL_DATABASE_URL at the CRM.

```powershell
$env:MODE='live'
.\.venv\Scripts\python.exe -m evaluation.runner
Remove-Item Env:MODE
```

For Playwright use an **empty migrated disposable CRM** with the default slots. It writes records and captures a screenshot. Stop the web servers first. Start the worker against that disposable database in fixture mode. From another root shell with the same DATABASE_URL, fixture mode and API_TOKEN exported run the following.

```powershell
$env:Path=(Resolve-Path .venv/Scripts).Path+';'+$env:Path
$env:BROWSER_CHANNEL='msedge'
npm.cmd --prefix frontend test
```

The CI workflow uses Chromium. Local results were 29 pytest passes, one Edge pass and a successful production build. Both [archived fixture passes](docs/fixture-report.md) scored 35/36 classifications, 12/13 Hot recall and 44/45 routes. Fixture runs now write to evaluation/fixture and leave the dashboard's live comparison intact. [Live report](docs/evaluation-report.md) · [Method and failure analysis](docs/method.md)

Use `python -m evaluation.audit` for offline consistency checks. With the live API and worker running, `python scripts/verify_live.py` creates synthetic records, consumes model tokens and reserves a simulated slot. Use a dedicated demo CRM with at least one free slot. To check the trace UI, supply the private API_TOKEN through the shell environment and run `node frontend/check-trace.mjs` with Edge installed. Avoid printing the token or adding it to shell history.

## Repository guide

backend contains API, policies, PostgreSQL access, graph, worker and tests. frontend contains Next.js and Playwright. supabase/migrations holds the schema. evaluation contains frozen cases, harness and results. prompts contains the output contract. scripts supports this Windows checkout.

[Coverage matrix](docs/requirements-matrix.md) · [Product brief](docs/mini-prd.md) · [Reflection](docs/reflection.md) · [Demo](docs/demo-walkthrough.md) · [Deployment](docs/deployment.md)

OpenAI Codex assisted with implementation, synthetic labels, testing and documentation. Review the assumptions, code and measurements before submission. The single operator credential, serial worker, synthetic identities, simplified conversation handling and simulated delivery limit this to an assessment environment.
