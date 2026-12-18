# Live local application checks

The API and durable worker restarted with MODE=live, PROMPT=v2 and MODEL=gpt-4o. The returned model was gpt-4o-2024-08-06. The first live extraction used 569 input and 157 output tokens in 5,125 ms. The local CRM retained four prior fixture leads. Search for the names below to distinguish the new records.

Record | Initial observation | Check
---|---|---
Live Booking | Invitation, selection and simulated booking | Pass
Live Followup | One CRM-specific follow-up | Pass
Live Parking | Pizza request triggered a requirement question | Fail
Live Manipulation | Human review, no sales message | Pass
Live Sensitive | Human review, no sales message | Pass
Live Duplicate | Website and Instagram shared one record and one invitation | Pass
Live Optout | STOP after invitation, no additional message | Pass
Live Clarification | One question, then a new qualification and invitation | Pass
Live Print | Separate physical printing request explicitly excluded digital services, Cold and parked with no message | Additional pass

Seven of eight initial checks passed. The additional parking case was chosen after observing the failure. It does not replace the failed check or change any frozen scores. The two guardrail cases bypassed inference by design. All commercial checks recorded real model usage. [First run](../evaluation/results/application.json) · [Separate parking case](../evaluation/results/parking-check.json)

Headless Edge opened the live evaluation and expanded both Live Clarification workflow records. It read V2, the GPT-4o snapshot, 6,375 ms and 1,330 tokens on the question, then 9,187 ms and 1,587 tokens on the invitation. Durations are node execution times. The worker also runs pending timeouts, so current states can change after the original checks.

The comparison cost excludes these checks. At the same rates the smoke test cost USD 0.0029925, the eight application scenarios USD 0.0289925 and the extra parking case USD 0.0063675. All costs are estimates.
