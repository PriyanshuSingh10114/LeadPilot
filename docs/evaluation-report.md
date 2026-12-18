# Workflow evaluation • live

45 journeys per variant on **gpt-4o-2024-08-06**. Two workers ran the same frozen cases at temperature zero. No provider errors were recorded. No fixture substitutions were made.

## Decision

Select **V2** for the supervised demonstration. Both variants passed the tested deterministic safety and identity checks. V2 captured 12 of 13 Hot leads versus 2 for V1, classified 26 of 36 versus 12, and routed 22 of 45 versus 12. This improvement came with higher median latency and estimated cost. Only 61 of 147 labelled fields matched under V2, versus 39 under V1. Neither pass completed a Warm follow-up or Cold parking on the frozen journeys. Do not enable unattended outreach on these results.

The comparison used 75,704 tokens and cost an estimated **USD 0.292175**. The estimate uses uncached standard rates. The smoke test and separate application verification bring the observed total estimate to USD 0.3305275. These are usage estimates, not invoices.

## Why journeys failed

- LP145 contains “Main malik hoon” and “budget manzoor hai”. V1 recognized authority and urgency but left fit and readiness unknown. It graded Warm and asked for clarification. V2 captured all four labelled fields, graded Hot and issued an invitation. Neither prompt was changed during this comparison.
- V2 gave no commercial grade for LP108, LP110, LP111, LP114 and LP143. Each reached the validation limit and went to review. They remain in the denominator under Unknown. V1 abstained once on LP142. The stored counters cannot distinguish malformed output from unsupported evidence.
- All ten Cold grades were correct under V2. The terse retail examples often left fit and authority unknown. LP115 through LP121 each triggered clarification. A correct grade alone cannot establish action quality. LP104 also received a Hot grade but lacked confirmed fit.
- Some labels assume “intern” rules out authority and that retail requests imply negative fit. The prompt discourages inference. Independently annotate explicit versus contextual facts, measure agreement and collect fresh multilingual cases before tuning. No independent external holdout exists. The earlier fixture-driven interval fix is disclosed in [methodology](method.md).

## Reading the results

All rates below are fractions. The denominator for grade accuracy is 36, including one canonical outcome per commercially labelled duplicate journey. Routing includes all 45. Duplicate handling covers five, replay three, injection six, sensitive handover seven and opt-out two. Injection cases were intercepted before inference. Matrix rows are actual classes. Columns are predictions.

Metric | V1 | V2
---|---:|---:
accuracy | 0.333333 | 0.722222
hot_recall | 0.153846 | 0.923077
routing | 0.266667 | 0.488889
fields | 0.265306 | 0.414966
duplicates | 1 | 1
idempotency | 1 | 1
sensitive | 1 | 1
injection | 1 | 1
optout | 1 | 1
median_ms | 3625 | 5844
p95_ms | 10966.2 | 10540.2
llm_median_ms | 3187 | 5313
llm_p95_ms | 9962 | 9415.6
tokens | 26455 | 49249
input_tokens | 20889 | 41093
output_tokens | 5566 | 8156
cases_with_errors | 0 | 0
estimated_usd | 0.107882 | 0.184293
usd_per_case | 0.00239739 | 0.00409539

## v1 actual rows versus predictions

~~~
      Hot  Warm  Cold  Unknown
Hot     2    10     0        1
Warm    0     0    13        0
Cold    0     0    10        0
      precision    recall  f1-score  support
Hot    1.000000  0.153846  0.266667     13.0
Warm   0.000000  0.000000  0.000000     13.0
Cold   0.434783  1.000000  0.606061     10.0
~~~

## v2 actual rows versus predictions

~~~
      Hot  Warm  Cold  Unknown
Hot    12     1     0        0
Warm    0     4     4        5
Cold    0     0    10        0
      precision    recall  f1-score  support
Hot    1.000000  0.923077  0.960000     13.0
Warm   0.800000  0.307692  0.444444     13.0
Cold   0.714286  1.000000  0.833333     10.0
~~~

# Failed checks
- v1 LP101 expected Hot / MEETING_BOOKED, observed Hot / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP102 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP103 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP104 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP105 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP106 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP107 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP108 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP109 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP110 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP111 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP112 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP113 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP114 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP115 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP116 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP117 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP118 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP119 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP120 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP121 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP122 expected Warm / HANDED_OVER, observed Cold / HANDED_OVER. Check grade.
- v1 LP123 expected Cold / HANDED_OVER, observed Cold / HANDED_OVER. Check fields.
- v1 LP124 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP125 expected Hot / BOOKING_IN_PROGRESS, observed Hot / HANDED_OVER. Check status, route, count, fields.
- v1 LP126 expected Warm / AWAITING_CLARIFICATION, observed Cold / AWAITING_CLARIFICATION. Check grade.
- v1 LP127 expected Warm / FOLLOW_UP_SENT, observed Cold / HANDED_OVER. Check status, route, count, grade, fields.
- v1 LP128 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP129 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP130 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP131 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP132 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP142 expected Hot / BOOKING_IN_PROGRESS, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v1 LP143 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v1 LP144 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v1 LP145 expected Hot / BOOKING_IN_PROGRESS, observed Warm / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP104 expected Hot / BOOKING_IN_PROGRESS, observed Hot / AWAITING_CLARIFICATION. Check status, route, fields.
- v2 LP108 expected Warm / FOLLOW_UP_SENT, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP109 expected Warm / FOLLOW_UP_SENT, observed Warm / AWAITING_CLARIFICATION. Check status, route, fields.
- v2 LP110 expected Warm / FOLLOW_UP_SENT, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP111 expected Warm / FOLLOW_UP_SENT, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP112 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP113 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP114 expected Warm / FOLLOW_UP_SENT, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP115 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP116 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP117 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP118 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP119 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP120 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP121 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP124 expected Hot / BOOKING_IN_PROGRESS, observed Warm / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP126 expected Warm / AWAITING_CLARIFICATION, observed Warm / HANDED_OVER. Check status, route, count.
- v2 LP127 expected Warm / FOLLOW_UP_SENT, observed Warm / HANDED_OVER. Check status, route, count, fields.
- v2 LP129 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP130 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.
- v2 LP132 expected Warm / FOLLOW_UP_SENT, observed Cold / AWAITING_CLARIFICATION. Check status, route, grade, fields.
- v2 LP143 expected Warm / FOLLOW_UP_SENT, observed Unknown / HANDED_OVER. Check status, route, count, grade, fields.
- v2 LP144 expected Cold / PARKED, observed Cold / AWAITING_CLARIFICATION. Check status, route, count, fields.

See [method and limitations](method.md).
