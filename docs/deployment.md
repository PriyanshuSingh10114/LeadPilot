# Vercel and Supabase deployment

[Frontend](https://leadpilot-ai-three-gilt.vercel.app) and [FastAPI liveness](https://leadpilot-ai-api-three.vercel.app/healthz) are deployed on the Vercel Hobby account. Choose **View published evaluation** for read-only access. The public summary is projected from the already published synthetic comparison by scripts/publish_report.py. No operator credentials are embedded. The original 90 journeys were not rerun.

## Verification boundary

A clean Edge session returned 200 and displayed 45 cases per variant, V2 Hot recall and routing, and failed cases. A first unauthorized browser check timed out during API configuration. After redeployment the browser received 401 from the correct API domain. The exact frontend origin was returned by preflight. Health returned 200 and unauthenticated scheduler access returned 401. The Next.js production build succeeded on Vercel. Local pytest passed 29 tests, including scheduler credential separation and batch bounds.

Hosted operator login, CRM persistence, inference, bookings, delivery, retries and scheduled processing remain unverified. Production credentials and a separate Supabase connection are pending. Existing live workflow checks used local PostgreSQL. Keep evaluator access read-only until verified.

## Remaining configuration

1. Create an empty dedicated LeadPilot Supabase project. Never use RequestFlow. In the SQL editor run [001.sql](../supabase/migrations/001.sql) once as owner. Confirm all 15 public tables have RLS and ordinary roles have no policies. Use the transaction pooler URI with TLS, port 6543 and a URL-encoded password as the private API project DATABASE_URL. Serverless connections disable prepared statements, use transaction-local settings and close after each transaction.
2. Store OPENAI_API_KEY, API_TOKEN and an independent SCHEDULER_SECRET as sensitive production variables on leadpilot-ai-api only. Use random tokens of at least 32 bytes. For evaluator access use a dedicated synthetic environment and exchange the operator token privately. Rotate it after the session. The API uses SERVERLESS=1, MODE=live, MODEL=gpt-4o, PROMPT=v2, INPUT_PRICE=2.50, OUTPUT_PRICE=10 and ORIGIN=https://leadpilot-ai-three-gilt.vercel.app. The frontend uses only NEXT_PUBLIC_API=https://leadpilot-ai-api-three.vercel.app/api.
3. From the repository root run python scripts/stage_api.py and deploy from .api-stage using vercel deploy --prod --project leadpilot-ai-api --yes. This allowlists runtime code, prompts and the original comparison. To rebuild the UI run python scripts/publish_report.py and deploy from frontend using vercel deploy --prod --project leadpilot-ai --yes. The Vercel projects use CLI deployments. A Git push alone does not redeploy them.
4. Verify both channels, deduplication, booking, review, opt-out, traces, evaluation and persistence after refresh with synthetic records. Rate limits are per process. Use a provider spending cap and restrict the operator token.
5. Save the same scheduler secret in Supabase Vault under leadpilot_scheduler. Review [schedule.sql](../supabase/schedule.sql) as database administrator. Its revocations affect extension access across that dedicated project. Run it only there. Confirm cron submission and HTTP 200 responses after at least one minute, then check that a due retry advances in the CRM. No scheduler execution is claimed.

## Bounded processing

Each accepted capture, reply or replay commits first, then synchronously processes up to two eligible jobs. The authenticated POST /api/internal/process-jobs accepts the scheduler bearer secret only. It can also be invoked manually. By default it processes up to four jobs and stops starting work after 45 seconds. An in-flight job may finish later. The Vercel function duration is configured for 180 seconds. Transaction locks and SKIP LOCKED protect claims. Disconnect or rollback releases locks without persisting an abandoned running state. The serverless idle transaction timeout provides a backstop. Due dates, retry counters and outbox suppression checks are reused. Local development retains python -m backend.flow.
