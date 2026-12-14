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

The [native report](native.json) matched byte for byte in two independent clones at the #483 snapshot in the plan. SHA-256 fa82de37976cad1dbd3ec48ee894f4fdefe7ebb129d992c75df530dfbe0824ea. [Historic readback](../../../../004/483/plan/2026-11-30-pr-616-actual.json). The five digest-verified, story-registered Codex receipts contain 793 complete native model intervals and explicit gaps. Core C23 checked their interval eligibility under a test registry contract. The native provenance comes from the pinned registrations, verified-native-model-items basis and sanitized source digests. No live provider authentication or other host is claimed.

| Metric | #483 result | Coverage |
| --- | ---: | --- |
| Direct Actual | 733,118 ms | Partial |
| Child Actual | 2,063,915 ms | Partial |
| Inclusive Actual | 2,797,033 ms | Partial |
| Working wall | 2,797,033 ms | Partial |
| Owner wait | Unknown | Unknown |
| All-phase elapsed | Unknown | Unknown |
| Implementation elapsed | Unknown | Unknown |

The pin predates the epic completion record. Child events cannot fill the missing boundary. See native.json for each actor, phase and attempt. Unsupported clients and hosts remain Unknown. The six C01 timing controls reproduced [the earlier readback](../2026-12-13-readiness/timing.txt). The [six qualification tests](test_private.py) passed. Synthetic controls cover the binding matrix including distinct actors, duplicate union, enclosed and unattended tools, open and answered requests, pending checkpoints, idle, C25 review work, handoff, scope changes and separate elapsed clocks. C27 regression tests check attempt invariants. No metric was written to Project Actual.

## Reproduce

Follow the intake setup outside the checkout. Use the specified private wheel in install/venv with wheel in install, pytest 9.2.0 and the exact wheel source's tests copied to tests. Keep reader at bc8063b with all required planning objects. Set epic-fresh and story-fresh to symlinks to each adopt.py output's fresh subdirectory. Make a second complete local clone called second, also clean and detached at bc8063b. From that disposable root with PACKET set to this directory run the following.

```sh
export PYTHONPATH="$PWD/reader:$PWD" PYTHONDONTWRITEBYTECODE=1
install/venv/bin/python -m pytest -qs "$PACKET/test_private.py"
(cd reader && ../install/venv/bin/python "$PACKET/../2026-12-13-readiness/timing.py") > c01.out
cmp c01.out "$PACKET/c01.txt"
(cd reader && ../install/venv/bin/python -m unittest discover -v -s tools/story_dashboard/tests)
for clone in reader second; do
  export READER="$clone" PYTHONPATH="$PWD/$clone:$PWD"
  install/venv/bin/python "$PACKET/qualified.py" "$clone" > "$clone.json"
  cmp "$clone.json" "$PACKET/native.json"
done
```

## Handoff to #247

Use the pinned, coverage-labelled values for private design and qualification. #2 supplies evidence and a test reader only. Core's ordinary close summary still skips Partial inputs, and A/B alone holds raw corrections. Any production path must implement and verify its own admission and revision handling. The owner deferred public distribution. M2 board authority, hosted publication and #247's own release prerequisites remain separate. No public release, production adoption or viewer launch is implied.

## Source review corrections and receipt recheck

The [first review](source-review-1.md) held #228 and #2. The revised reader takes the draft path in the observation, verifies graduation and origin before merging the second numeric claim, rejects an unknown path and holds a conflicting numeric assignment. The [61 dashboard tests](dashboard-tests.txt) include TimingAttribution.test_legacy_admission_and_overlap_preserve_unaffected_direct_evidence, test_cross_story_overlap_holds_only_the_shared_time and test_unsupported_supersession_holds_only_bound_target. [Six private tests](private-tests.txt) and [137 Core regressions](core-tests.txt) passed. [C01 rerun](c01.txt) matched the intake. The correction exercise demonstrates only the two explicitly simulated assignments.

Each native report now identifies both missing markers per story and the idle row counts. The source digest in the registered receipt is format-checked, not recomputed from private provider logs. Core uses the unit fixture's registered contract for eligibility. Both clean code checkouts loaded their own pinned reader and independently reproduced the same report. Unclaimed hosts remain outside scope.

The [live recheck](recheck.json) verified all 22 delivery epics and ten prerequisites Completed and Done, 23 merged trunk PRs matching the [delivery map](../2026-12-13-readiness/landings.json), and ancestry through 1cd252acaace6263338be261bdeccf97d999923b. [#228](https://github.com/kburson/aitm/issues/228), [#229](https://github.com/kburson/aitm/issues/229) and [#2](https://github.com/kburson/aitm/issues/2) each contain the [pinned owner decision](https://github.com/kburson/aitm/blob/44e8050959ad1f36e77f3ee6a18cb4c23eaa4a9d/.aitm/stories/000/2/plan/2026-12-13-qualification/plan.md). Close children before the tracker after independent acceptance.
