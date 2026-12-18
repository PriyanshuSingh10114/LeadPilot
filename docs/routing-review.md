# V2 routing review and final verification

The [frozen comparison](../evaluation/results/comparison.json) measured 22 correct routes out of 45 (48.89%). Classification alone covers only 36 journeys. This review groups the 23 missed routes by observable outcome without double counting.

Outcome | Count | Cases | Evidence and interpretation
---|---:|---|---
No validated grade | 5 | LP108, LP110, LP111, LP114, LP143 | Each Warm journey ended in review with Unknown and two rejected attempts. The archive cannot distinguish a schema violation from unsupported evidence. No provider error was recorded.
Wrong grade and clarification | 4 | LP112, LP113, LP129, LP132 | Warm was expected, Cold was observed. Fit, readiness, urgency and authority were null in the recorded comparison fields. Insufficient positive evidence lowered scores. This differs from an arithmetic error.
Correct grade but excess clarification | 11 | LP104, LP109, LP115–121, LP130, LP144 | One Hot, one Warm and nine Cold grades were right. Unknown fields triggered a question before routing. In particular, a missing fit signal is different from explicit non-fit. The labels assume more context than the conservative policy accepts.
Multi-turn review | 3 | LP124, LP126, LP127 | The expected invitation, question or follow-up became handover. The jobs recorded at least two validation failures across turns. Earlier grades can survive a failed reply. LP124 retained Warm instead of Hot. The archive lacks per-turn rejection reasons, so attributing all three to a router defect would overstate the evidence.

Thus 15 misses ended in clarification and eight in handover. No threshold or score arithmetic defect was demonstrated. The original export contains only the labelled subset of fields, so complete point-by-point reconstruction is impossible. A high-confidence commercial grade does not bypass consent, safety or uncertain service fit. Automatically parking every Cold score would risk losing incomplete buyers.

## Changes after measuring

The review prompted two general changes. The worker asks about unknown service fit before budget when a requirement is already known. It reuses the exact stored qualification on a no-reply deadline, avoiding paid re-extraction and a new opportunity to lose validated facts. New rejected passes flag any retained prior grade in the trace. This does not solve every unnecessary clarification. No thresholds, labels or prompt versions changed. No full paid rerun was performed and no uplift is claimed. See the [earlier tuning disclosure](method.md). There is no independent external holdout.

## Local checks after changes

- 27 pytest passes, one Edge Playwright pass against an isolated fixture schema, TypeScript no-emit check and Next.js production build passed. No lint script is configured.
- [Four selected demo checks](demo-check.json) passed in a rollback-only PostgreSQL schema using the actual workflow. The three commercial scenarios used GPT-4o V2 and 2,977 tokens. The adversarial case was intercepted before inference. These were known demonstration examples, including the explicit printing request, not independent test data. The [original pizza failure](application-verification.md) remains recorded.
- The authenticated Edge dashboard displayed both stored clarification traces and the live comparison. Unauthenticated dashboard access returned 401. Liveness and frontend returned 200. The local CRM has 15 RLS-enabled tables, 32 indexes, 15 primary keys and 14 foreign keys. These checks do not establish hosted availability.
- Repeat the offline checks with `python -m evaluation.audit` and `python -m pytest -q`. The optional `python -m evaluation.demo_check` uses paid inference, requires the separate EVAL_DATABASE_URL and writes only the demo check JSON. The original comparison remains unchanged.
