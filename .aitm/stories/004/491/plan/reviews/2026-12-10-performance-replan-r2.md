# Independent EP22 performance amendment review, round 2

Claude review session `1e3b64d8-043c-41df-9fb7-49a98f08ba4a`. Reviewed draft SHA-256 `7247da7cb8c4a2302df2e49f54ba925fea481b9ecb5bf6c93fee63c7044906da`, recomputed by the delivery coordinator.

# EP22 amendment re-review, revision 2

**PASS** for the amendment (scope, decomposition and authority separation only). That is subject to the caveats under "What I could not verify" and the clarifications below. I have not reviewed any implementation. This is not JIT, Develop or release authorization.

## What I could not verify
- **Hash.** I had no shell, so I could not compute the SHA-256. The `7247da7c…` value you supplied is unverified. Please confirm it before acceptance.
- **Source tree.** This checkout contains no `packages/**` source. I could not confirm that `cli/explanation.py`, `store/fetch.py`, `store/objects.py` or `config.py` exist at base `e7fd060`.
- **Predecessor issues.** `2026-12-10-upstream.json` does not mention #55, #240, #691, #831 or #1104. They appear only in draft line 7, so their identity and Done status rest on the draft alone. The draft correctly defers this to JIT.

## Disposition of round 1 required findings

| # | Disposition | Basis |
|---|---|---|
| 1. Sixth leaf identity and contract | **Resolved** | Line 7 gives the key `EP22/C52-read-path`, parentage, rank 5, P1/S, 4 h, target branch and predecessors. Line 9 gives owned paths and says Git fact batching is outside C52's lazy-import boundary. Line 11 gives test-first negative cases: moved ref, symbolic or unavailable ref, unprovable custody, missing or stale index, cold process, and full C78 transition with unknown and pending evidence. Rank 5 sorts ahead of #68's rank 10 in the ranks file. |
| 2. Copied-harness ordering inversion | **Resolved** | Line 19 limits #68 to disposable probes using the source C01 conftest. C59/#69 owns the copied-harness probes, and #68 has no dependency on that harness. |
| 3. Unlisted xdist pin | **Resolved** | Line 17 adds `pyproject.toml` and `uv.lock` to #68 and says the pin is new to the Core lock. It serializes those edits before #70, which matches the C03→C53 ownership rows in the pinned plan. Line 21 amends #69's runner and manifest. |
| 4. Declared 10 s fixture | **Resolved, with one caveat** | Line 19 declares the hardware, five repeats, a 10 s per-run ceiling and a 9 s median. It fixes the controller/worker wording and adds order-perturbation and node-inventory checks. Other hosts record time but must still pass the suite, and the released-wheel run must include the laptop fixture. See caveat A. |
| 5. Feasibility and failure consequence | **Resolved, with a wording gap** | Line 13 adds a 0.5 h checkpoint, a numeric 135 ms criterion, and a halt that holds #68–#72 without relaxing 150 ms. See clarification B. |
| 6. Stale records and estimates | **Resolved as a plan** | Line 25 lists the records to reconcile and the new forecast of 20.5 h (15.5 + 4 + 0.5 + 0.5). #68 and #69 each go to 3.5 h. This is not yet applied: `story.md` still shows children `[68..72]` and 15.5 h, as expected before acceptance. |
| 7. Authority separation | **Resolved** | Lines 25–27 separate amendment acceptance, per-leaf JIT/Develop/review, and release. They say reservation starts no clock and #72 needs its own release authority. |

## Remaining items
No hard blocker remains. Two items need a decision or an edit before the amendment is published as active.

**A. Owner decision on the 10 s budget (my recommendation, not an established requirement).**
- The accepted design says "Unit suite: under 10 s" (`core-design.md:660`). The serial suite takes about 30.5 s, so the budget is met only with `-n 8` on a named laptop.
- Line 19 treats this as an interpretation but does not say who approves it.
- The established authority is only that line 25 routes anything outside the owner's split-and-rebalance instruction to the owner. That route clearly covers the new leaf, estimates and dependencies. It does not clearly cover redefining how an accepted design budget is measured.
- I recommend recording an explicit owner determination on this point, rather than letting leaf acceptance carry it implicitly.

**B. Clarify whether 135 ms is a checkpoint or a delivery gate (my recommendation).**
- Line 13 requires five consecutive invocations at or below 135 ms on all three commands, in the same sentence as the 0.5 h prototype checkpoint.
- Say whether that is the checkpoint pass condition or the final acceptance gate. As written, a 0.5 h prototype may be held to the full acceptance bar.
- Also state that the fixture is the provisional one-story C49 fixture. The baseline says that fixture is not sufficient for qualification, and #68 is the one that measures the release corpus.

## Minor notes (not blockers)
- Line 11 says "where possible" for the injected-fault cases. I'd make them mandatory, or require a stated reason for any exception.
- The reference fixture pins an exact macOS patch version, 26.6.2. An OS update would void the reference, so consider "macOS 26.x, recorded".
- The 4 h estimate carries real risk. The baseline shows a 0.34–0.60 s gap against roughly 0.08–0.11 s of measured import cost, and the rest depends on reducing 22 and 39 Git process starts. The halt rule covers this, so it is an acceptance risk rather than a defect.

## Criteria check
- **C52:** preserved. The 150 ms, 1 s and 10 s thresholds and the full explanation requirement are kept with no waiver.
- **C59:** preserved, since the ordering is fixed and the xdist runner is carried into the manifest.
- **C60:** preserved, since it reuses the manifest and the laptop-fixture rule.
- **EP22 acceptance:** preserved once the line 25 reconciliation is actually applied after acceptance.
