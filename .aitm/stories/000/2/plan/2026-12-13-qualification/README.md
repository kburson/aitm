# Private Core qualification results

[Owner-approved scope and checks](plan.md) · [Initial failure](plan-review.md) · [Revised plan acceptance](plan2.md) · [Migration, test and delivery inventory](../2026-12-13-readiness/README.md)

## #228

The [qualification reader](qualified.py) verified the original C48 parent and every input against its archived or retained counterpart and receipt digest. It projected the pinned parent through the historical dashboard after that verification. The #181 view reproduced 10,605,711 ms Partial (13,754 direct). #111 reproduced 774,000 ms implementation elapsed with Unknown all-phase elapsed. Empty usage and injecting an unverified usage receipt into the timing input yielded identical timing facts. All 3,144 original paths across both pins retained their bytes. See the intake for the initial declaration refusals, replay, C51 index equality and snapshot digests.

The following assignments are simulated. They do not change historical facts. On a disposable local Core ref the reader checked a versioned assignment manifest and both story files against the authorized fixture for each revision. It mapped one real 9,843 ms registered checkpoint through the pinned timing fold. The source key, original digest, prior revision digest and ordered bounds bind the revisions. Only the exact two approved sets of assignments are admitted.

| Pinned view | #181 direct ms | #186 direct ms | #181 inclusive ms |
| --- | ---: | ---: | ---: |
| Original | 13,754 | 4,087,308 | 10,605,711 Partial |
| First 4,000 ms stay on #181 | 7,911 | 4,093,151 | 10,605,711 Partial |
| Entire checkpoint moves to #186 | 3,911 | 4,097,151 | 10,605,711 Partial |

A fresh clone and original reader agreed on all three pins. A missing story file, wrong identity, overlapping split, unsupported assignment and stale retry were held. Interruption before the ref transaction left the old pin intact. Lost acknowledgement after the transaction recovered the exact new pin without another commit. The undeclared disposable apply was refused. A separate draft control verified #2's archived graduation against its migration origin and counted the draft and graduated identity once, followed by a scope switch. Unknown alias failed. A/B tests cover unsupported raw supersession, identity conflicts and unlinked seed overlap.

## #229

The [native report](native.json) matched byte for byte in two independent clones at the #483 snapshot in the plan. SHA-256 13229a66ada4b0d28fa29353977c3ebf614f03457d2778f946e8c583ffed6d0c. [Historic readback](../../../../004/483/plan/2026-11-30-pr-616-actual.json). The five digest-verified, story-registered Codex receipts contain 793 complete native model intervals and explicit gaps. Core C23 checked their interval eligibility under a test registry contract. The native provenance comes from the pinned registrations, verified-native-model-items basis and sanitized source digests. No live provider authentication or other host is claimed.

| Metric | #483 result | Coverage |
| --- | ---: | --- |
| Direct Actual | 733,118 ms | Partial |
| Child Actual | 2,063,915 ms | Partial |
| Inclusive Actual | 2,797,033 ms | Partial |
| Working wall | 2,797,033 ms | Partial |
| Owner wait | Unknown | Unknown |
| All-phase elapsed | Unknown | Unknown |
| Implementation elapsed | Unknown | Unknown |

The pin predates the epic completion record. Child events cannot fill the missing boundary. See native.json for each actor, phase and attempt. Unsupported clients and hosts remain Unknown. The six C01 timing controls reproduced [the earlier readback](../2026-12-13-readiness/timing.txt). The [four qualification tests](test_private.py) passed. Synthetic controls cover the binding matrix including distinct actors, duplicate union, enclosed and unattended tools, open and answered requests, pending checkpoints, idle, C25 review work, handoff, scope changes and separate elapsed clocks. C27 regression tests check attempt invariants. No metric was written to Project Actual.

## Reproduce

Follow the intake setup outside the checkout. Use the specified private wheel in install/venv with wheel in install, pytest 9.2.0 and the exact wheel source's tests copied to tests. Keep reader at bc8063b with all required planning objects. Set epic-fresh and story-fresh to symlinks to each adopt.py output's fresh subdirectory. Make a second complete local clone called proof. From that disposable root with PACKET set to this directory run the following.

```sh
export PYTHONPATH="$PWD/reader:$PWD" PYTHONDONTWRITEBYTECODE=1
install/venv/bin/python -m pytest -qs "$PACKET/test_private.py"
for clone in reader proof; do
  install/venv/bin/python "$PACKET/qualified.py" "$clone" > "$clone.json"
  cmp "$clone.json" "$PACKET/native.json"
done
```

## Handoff to #247

Use the pinned, coverage-labelled values for private design and qualification. #2 supplies evidence and a test reader only. Core's ordinary close summary still skips Partial inputs, and A/B alone holds raw corrections. Any production path must implement and verify its own admission and revision handling. The owner deferred public distribution. M2 board authority, hosted publication and #247's own release prerequisites remain separate. No public release, production adoption or viewer launch is implied.
