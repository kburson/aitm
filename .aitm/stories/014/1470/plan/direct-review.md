# #1470 · Independent direct reviews

Codex authored and responded. Grok 4.7 High reviewed each target in a fresh direct CLI session, resuming only for revisions of that target. Each review had a 20-round limit. Review evidence is declared manual. No production or issue closure credit.

| Target | Accepted round | SHA256 |
|---|---:|---|
| [Design](../design/design.md) | [3](xpr/design/reviewer-response-3.md) | 8d07dca84af5c4f38f7020831c554b4e82e0fd9ee89f3333b9b310c0534b1d69 |
| [Plan](plan.md) | [2](xpr/plan/reviewer-response-2.md) | 2cc6d7a89d657053d6570b6308e0ec0275f3e317227369f1239be39fbe88fdc3 |
| [Candidate diff and results](results.md) | [1](xpr/results/reviewer-response-1.md) | f6a38dbf8e80b82e6c392447e1469f0e6b1b064389e8988317e0f6f603c823e1 |

The [round log](xpr/verified) records target hashes and reviewer milliseconds. Each review folder retains exact prompts, earlier targets, responses, author dispositions, usage and timestamps. Verified the CLI session identities privately and compared target bytes, verdict hashes, request and response digests. Private transport logs remain outside planning.

## Agent Cost

| Participant | Cached input | New input | Output | Reported USD | Billed USD |
|---|---:|---:|---:|---:|---:|
| Codex | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High, six calls | 104960 | 123626 | 88153 | 0.281741 | unknown |

Input columns follow the CLI's separate cache-read and input counters. Cumulative charge through local placement is 12.90 of 19 agent-hours, rounded up, including the prior 12.26, elapsed time from 21:42:30 UTC on 27 December and 948.759 reviewer seconds in addition to elapsed time. This is a conservative shared budget record, not a posted Actual.

## Validation boundary

[Driver](xpr/repair.py) and [runner](xpr/run) are records of a private test using retained disconnected inputs, not a standalone deployment script. P denotes the pinned planning checkout, R the retained migration fixture and N the prior source rehearsal. The driver reads the reviewed design and plan from its private docs folder. The two runs used separate fresh clones and network-denied sandboxes. Compare [first output](xpr/test2) with [second output](xpr/test3). The diff and review prompts retain literal unified diff context spaces. Test objects and temporary declarations are never live inputs.
