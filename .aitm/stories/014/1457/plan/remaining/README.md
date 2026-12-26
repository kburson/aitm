# #1457 · Disconnected continuation

[Results](results.md) · [Earlier checkpoint](../workflow-results.md) · [Recorded Git events](run/ledger.log) · [Review refusal](run/audit.log) · [Agent Cost](../../story.md#agent-cost)

| Target | Rounds | Independent Grok 4.7 High | Portable bundle |
|---|---:|---|---|
| [Continuation Design](design.md) | 1 | [Accepted](reviews/design/reviewer-response-1.md) | [Validation](reviews/design/validation.txt) |
| [Continuation Plan](plan.md) | 2 | [Accepted](reviews/plan/reviewer-response-2.md) | [Validation](reviews/plan/validation.txt) |
| [First Child Plan](prose/plan.md) | 1 | [Accepted](prose/reviews/plan/reviewer-response-1.md) | [Validation](prose/reviews/plan/validation.txt) |
| [Structured Child Plan](child/plan.md) | 1 | [Accepted](child/reviews/plan/reviewer-response-1.md) | [Validation](child/reviews/plan/validation.txt) |
| [Continuation Results](results.md) | 1 | [Accepted](reviews/results/reviewer-response-1.md) | [Validation](reviews/results/validation.txt) |

Codex authored and responded. Direct CLI with `--model grok-4.7 --reasoning-effort high`, independent fresh session per target and a twenty-round limit each. Declared manual assurance. Each review folder contains the exact exchanges, hashes, provider usage and validated portable record. The first child plan is historical. Only the structured child plan was used for managed pickup. The last verdict covers the partial report, with no feature or live credit.

The first copy retained stale machine observations. The first successful run and the structured replay each used a fresh copy of the private checkpoint. The [drivers](drivers/) are inspection excerpts for the second run, with no credentials, live schema snapshots, raw provider transport or private fixture included. The local coordinator, test draft file, signing roles and SQLite service are test inputs. Only the three recorded Status changes count as new provider effects in that run. No subject feature edits.

From this directory verify the evidence using `shasum -a 256 -c manifest.txt`. Compare run/ledger.log and run/after.log, then run/final.log and run/after-status.log. The separate reads are byte-identical. The first attempt without a phase had no qualified runtime. The scoped attempt reached the installed guard and left a local refusal record. The diagnostic assumption that even the local tip would stay unchanged failed. The independent audit checked both tips and the actual local diff.

About 181 elapsed minutes including waits across five windows through 06:49 UTC on 26 December 2026. Exact active time and author usage unknown. Ten active agent-hours maximum.
