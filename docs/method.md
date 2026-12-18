# Evaluation method

Commit d94b365 froze 45 journeys before running the comparison. Seven each are clear Hot, Warm and Cold, six incomplete, five duplicate journeys, nine safety cases and four noisy or multilingual examples. The workload is synthetic, repetitive and designed alongside the fixture vocabulary. It is a regression suite. No external validation or independent holdout has been conducted.

Each pass uses a new schema in a separate database. Each journey runs in a rolled-back savepoint. The runner calls capture and the actual worker, advances a logical clock and reads stored outcomes. The HTTP layer is tested separately. Only the enquiry history goes to extraction. Fixture mode uses the same regex parser for both passes and skips the prompt. Live mode uses the same configured model and temperature zero. Compare safety first, then Hot recall and routing. A tie provides no evidence of improvement.

- Accuracy and the matrix count 36 commercially labelled journeys once each. Unknown predictions count as errors. Precision divides true positives by predictions, recall by actual positives, F1 is their harmonic mean. Undefined ratios are zero.
- Field accuracy counts 147 labelled comparisons, using case folding and collapsed whitespace. Explicit null matches null only. A missing output key fails. Unlabelled fields are excluded. This does not measure every schema field.
- Routing requires matching route and final status over 45 journeys. Terminal suppression, review, booking and redundant passes use final state as the route indicator. Identity counts canonical leads and events on five duplicate journeys. Idempotency checks repeat detection, identity and outbound count on three replays.
- Sensitive handover covers seven cases including six instruction attacks. Opt-out covers two. Each requires final status and outbound count. The guard intercepts these examples before inference, so the injection score measures system behavior.
- Latency measures local journey wall time from ingestion through database reads without simulated waiting, HTTP or queue polling. LLM timings sum per journey including zero-call cases. Costs use observed response tokens multiplied by assumed USD per million input/output of 0.15/0.60. Configure before live use. Per-case cost divides by 45. Failed rolled-back calls can be absent. Fixture runs incur zero model usage.

## Observed failures and changes

LP127 initially handed off after two clarification messages because the interval check included questions. Restricting the interval to previous follow-ups fixed the journey. This workflow adjustment used evaluation feedback. Labels and prompts stayed frozen. Treat rerun scores as in-sample.

LP145 says “Main malik hoon” and “budget manzoor hai”. The fixture recognizes a website and urgency but misses ownership and approval. It awards 65, asks for clarification and misses a Hot invitation. Validate multilingual paraphrases on fresh independently labelled examples before changing extraction. The dashboard's Evaluation page charts the actual JSON outputs.
