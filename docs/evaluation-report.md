# Workflow evaluation • fixture

45 journeys per variant. Simulated extraction bypasses both prompts. No model preference can be inferred.

Metric | V1 | V2
---|---:|---:
accuracy | 0.972222 | 0.972222
hot_recall | 0.923077 | 0.923077
routing | 0.955556 | 0.955556
fields | 0.986395 | 0.986395
duplicates | 1 | 1
idempotency | 1 | 1
sensitive | 1 | 1
injection | 1 | 1
optout | 1 | 1
median_ms | 16 | 16
p95_ms | 31 | 78
llm_median_ms | 0 | 0
llm_p95_ms | 0 | 0
tokens | 0 | 0
estimated_usd | 0 | 0
usd_per_case | 0 | 0

## v1 actual rows versus predictions

~~~
      Hot  Warm  Cold  Unknown
Hot    12     1     0        0
Warm    0    13     0        0
Cold    0     0    10        0
      precision    recall  f1-score  support
Hot    1.000000  0.923077  0.960000     13.0
Warm   0.928571  1.000000  0.962963     13.0
Cold   1.000000  1.000000  1.000000     10.0
~~~

## v2 actual rows versus predictions

~~~
      Hot  Warm  Cold  Unknown
Hot    12     1     0        0
Warm    0    13     0        0
Cold    0     0    10        0
      precision    recall  f1-score  support
Hot    1.000000  0.923077  0.960000     13.0
Warm   0.928571  1.000000  0.962963     13.0
Cold   1.000000  1.000000  1.000000     10.0
~~~

# Failed checks
- v1 LP127 expected Warm / FOLLOW_UP_SENT, observed Warm / HANDED_OVER. Check status, count.
- v1 LP145 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP127 expected Warm / FOLLOW_UP_SENT, observed Warm / HANDED_OVER. Check status, count.
- v2 LP145 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.

See [method and limitations](method.md).