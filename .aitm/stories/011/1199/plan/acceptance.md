# Independent planning acceptance for #1199

Grok 4.7 passed the [specification](../design/metrics.md) and [implementation plan](implementation.md) in separate reviews. The plan review included the accepted specification and the same epic and twelve child descriptions used in the design review.

The peer-review wrapper could not establish primary checkout authority. These are direct Grok CLI verdicts under the owner's request for independent review. They carry no native workflow transition, implementation authorization or delivery credit. Each fresh review received the pinned documents as text without repository tools. These reviews assess the documents. Code, live capture and provider behavior still require qualification.

## Review receipts and agent cost

| Round | Verdict | Candidate | Evidence | Cached input | New input | Output | CLI USD |
|---|---|---|---|---:|---:|---:|---:|
| [design1](../design/reviews/grok-4.7-round-1.md) | PASS | [d09288615](https://github.com/kburson/aitm/blob/d09288615607b9960e81e66b1f4a92cb59d0547f/.aitm/stories/011/1199/design/metrics.md) | [manifest](../design/reviews/grok-4.7-round-1.json) | 8,832 | 21,384 | 13,059 | 0.04268292 |
| [plan1](./reviews/grok-4.7-round-1.md) | FAIL | [b80006bf9](https://github.com/kburson/aitm/blob/b80006bf956fc610e2cee58587bb2ff420605299/.aitm/stories/011/1199/plan/implementation.md) | [manifest](./reviews/grok-4.7-round-1.json) | 8,832 | 25,974 | 9,409 | 0.03835812 |
| [plan2](./reviews/grok-4.7-round-2.md) | FAIL | [e4a628874](https://github.com/kburson/aitm/blob/e4a62887492bc793161e8945c57f9d0ca35de2de/.aitm/stories/011/1199/plan/implementation.md) | [manifest](./reviews/grok-4.7-round-2.json) | 8,832 | 26,306 | 8,514 | 0.03675808 |
| [plan3](./reviews/grok-4.7-round-3.md) | FAIL | [268c3ccb3](https://github.com/kburson/aitm/blob/268c3ccb375d77b95766bcc671b776c395bad6d7/.aitm/stories/011/1199/plan/implementation.md) | [manifest](./reviews/grok-4.7-round-3.json) | 8,832 | 26,851 | 9,562 | 0.03926660 |
| [plan4](./reviews/grok-4.7-round-4.md) | PASS | [054670dab](https://github.com/kburson/aitm/blob/054670dabbf6055777231e0481a7b511400b560d/.aitm/stories/011/1199/plan/implementation.md) | [manifest](./reviews/grok-4.7-round-4.json) | 8,832 | 27,240 | 10,457 | 0.04135692 |

The CLI reports cache reads separately from input. Output already includes reasoning. Amounts are provider figures with no verified invoice. This table covers the independent reviews only. Review turnaround does not establish engaged effort.

To verify, read the files at the candidate commit in manifest order. Check each SHA-256 against the original bytes. Start with the UTF-8 instruction and append a newline, three hyphens, a space, the relative path, a space, three hyphens, a newline and the original bytes for each file. Compare the resulting digest with the prompt hash. Check the adjacent Markdown verdict against its file hash. The epic's navigation links were added after review.

## Findings and dispositions

The specification passed with optional clarifications. The plan makes them executable without changing the reviewed specification.

- #1200 and #1201 distinguish empty, partial and evidenced zero. #1208 preserves 180 ms when the board rounds it to zero.
- #1204 compares identical board timestamps across different worker arrangements.
- #1201 and #1209 distinguish owner-only waits from review queues and test a trailing CI hour with average concurrency 0.5.
- #1208 explicitly protects the December 15 reconstructions.

The first plan review identified two material gaps. Both were addressed in [e4a628874](https://github.com/kburson/aitm/commit/e4a628874).

1. A reducer returning 20 minutes gross and no closed gap could satisfy the original net-only test. #1201 now requires 30 gross, 10 closed and 20 net minutes. It also verifies every deduction in the 100-minute case.
2. The independent comparison could have counted an unattended job as worker activity or omitted deductions. #1210 now classifies each segment independently, deducts each exclusion once, counts only positively evidenced actors and compares the individual measures. It checks the reopen, parking and trailing CI examples before live comparisons.

The revised plan also adopts all three optional suggestions. #1203 requires exactly 10 ms for overlapping engagement by one actor. #1201 holds out-of-cycle child activity without an explicit independent scope. #1207 validates the pricing input through the #1200 contract.

The second plan review identified four additional material gaps. [268c3ccb3](https://github.com/kburson/aitm/commit/268c3ccb3) addresses all four.

1. #1201 and #1207 require separate acknowledgment identities and tests for an internal child finishing at hour 1 and its root finishing at hour 5.
2. #1201 checks clock comparability before sorting and requires partial coverage when causal order or overlap remains unresolved.
3. #1201 holds Actual on conflicting parking. #1205 conserves 60 shared minutes at the parent and leaves the six unsupported child shares unknown.
4. #1210 now requires independent results for every specification F case before live qualification, including all four worker configurations, shared work and recovery controls.

The same revision adds per-grant and board diagnostics in #1209 and distinguishes unit test coverage from measurement coverage.

The third plan review identified three material issues. [054670dab](https://github.com/kburson/aitm/commit/054670dab) resolves them.

1. #1201 and #1210 take parking and owner blocks only from the measured scope. Only ongoing work is aggregated across its subtree. Each child-only counterexample keeps the full 100 parent minutes.
2. #1202 quarantines a session switch without prospective authorization. The destination cannot inherit verified time.
3. #1202 registers the adapter externally and #1207 injects ports. Core must continue to support legacy Close and report unsupported timing when no observer is available.

The same revision adds the sequential reducer check, explicit cache and reasoning examples and the subscription allocation rule.

The fourth plan review passed with no material findings. Its optional reminders apply at execution. Re-estimate the preliminary 43.5 agent-hours before dispatch and run Core in isolation as required by the plan. In the #1210 worksheet use the referenced #1201 parking conflict result, partial coverage with no verified Actual. Both accepted documents remain byte-for-byte unchanged.
