# Assessment traceability

Area | Weight | Evidence | Outstanding verification
---|---:|---|---
Workflow and agent design | 15 | backend/flow.py, graph, waiting jobs and transition history | Overlapping jobs and sustained load
Qualification and scoring | 20 | backend/policy.py, prompts/schema.json, boundary tests | Semantic validity, multilingual coverage
Evaluation rigor | 20 | evaluation/datasets/v1.json, runner.py, audit.py, results | Independent external holdout
CRM, routing, reliability | 15 | supabase/migrations/001.sql, replay and conflict tests | Hosted Supabase, load and crash testing
Guardrails | 10 | backend/main.py, opt-out, injection and cap cases | Multi-user controls and real sender verification
Product thinking | 10 | mini-prd.md, demo-walkthrough.md | Field KPI validation
Code, documentation, demo | 10 | README, CI configuration, Edge screenshot | Hosted CI run and video

Bonus evidence includes dashboard timelines, feedback, Hinglish examples and comparative charts. Weights reproduce the requested rubric. No self-awarded score.

[Live application verification](application-verification.md) and [measured prompt comparison](evaluation-report.md) document remaining errors. The demonstration uses stored local records.
