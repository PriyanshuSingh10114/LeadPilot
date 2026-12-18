# Hosted release checklist

1. Create an empty dedicated Supabase project for LeadPilot. Keep RequestFlow separate. Copy the PostgreSQL connection URI with TLS into the backend secret store as DATABASE_URL. Apply supabase/migrations/001.sql once as the backend owner using the SQL editor. Verify all 15 tables have RLS and no public policies. Use another empty database for evaluation.
2. Build from repository root with `docker build -f backend/Dockerfile -t leadpilot .`. On a persistent Python or container host create one API service using the platform PORT (default 8000) with GET /healthz for liveness and the image default command and one always-running worker with `python -m backend.flow`. Inject the same private configuration into both. Use fixture first. Set a fresh long API_TOKEN. Keep OPENAI_API_KEY in the worker secret store when enabling live mode.
3. Import frontend as the Vercel project root using Next.js. Set NEXT_PUBLIC_API to the HTTPS backend URL ending in /api. Build with `npm run build -- --webpack`. Set ORIGIN on the API to the exact deployed frontend origin without a trailing slash. Restart the service.
4. Verify unauthenticated requests receive 401. Sign in privately and follow the demo on synthetic data. Check audit records, test opt-out, restart the worker during a pending clarification and confirm recovery. Keep access private until the security checklist is complete. Regenerate results separately and rebuild the backend image to update its report.

No remote deployment, hosted migration or live URL was verified.
