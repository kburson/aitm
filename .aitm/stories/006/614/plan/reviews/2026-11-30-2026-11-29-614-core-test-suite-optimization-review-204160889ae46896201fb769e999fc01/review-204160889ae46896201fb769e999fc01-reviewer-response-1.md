<!-- ai-peer-review-template version="1" digest="sha256:78e9a634af9d540baaf6790db82952eaf39cf7ab59a6cdc7938319ae07a4cbed" -->

<!-- protected-frontmatter -->

---
schema: "ai-peer-review.response/v1"
review_id: "review-204160889ae46896201fb769e999fc01"
role: "reviewer"
turn: 1
commit_mode: "normal"
authority_assurance: "unavailable"
artifact_path: ".aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md"
artifact_commit: "02843fb5108ce6b0a0d98c7f82e4a0c0a43194b1"
artifact_blob: "6c83c0a9ce6645e525dd9c4e79c731188fef946c"
artifact_digest: "sha256:b0dbf675d6995ede213bcb87d8dba639bcbff4bb8c19088302c08df453f0aef4"
agent:
  host: "claude-code"
  provider: "anthropic"
  model_id: "claude-opus-5-5"
  model_display: "claude-opus-5-5"
  session_fingerprint: "sha256:9d4e3f5fdc24a804dfa787209a08d73bfdb6ebb96ff4a1673fbe550112e80a42"
  identity_source: "runtime"
started_at: "2026-11-30T02:16:03.498Z"
submitted_at: "2026-11-30T02:17:41.612Z"
finding_ids: ["R1-F001","R1-F002","R1-F003"]
answered_finding_ids: []
acknowledged_supplement_ids: []
---

Mode: `normal`

## Summary

Revisions requested. This is an independent cross-provider (XPR) review by an Anthropic model (`claude-opus-5-5`) of the #614 draft plan `.aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md`, at the digest in the frontmatter above.

Reading order: the plan in full; `.aitm/stories/006/614/story.md`; and the #482 qualification-hold record the plan cites (`.aitm/stories/004/482/plan/2026-11-29-pr-605-qualification-hold.md`). This planning worktree does not contain `packages/aitm-core`, and I made no network calls. So I did **not** read the linked C32/C19 sources at `21ac4fb3…`. Claims about those files below come only from the plan text and the hold record, and are labelled where it matters.

The per-test boundary tables are careful. Each mocked or typed path keeps a real Git, lock or clone witness for the behaviour it replaces. The plan names the existing production decision paths, so fakes supply inputs and do not make decisions. It also keeps out of scope the production Git optimization, the CI timeout and the Usage work. I found no boundary row that drops a real-concurrency or durability contract without a named witness.

Two plan-level gaps block acceptance:

1. The success criterion is not linked to the problem that motivates the story and holds #48. That problem is the hosted Core job on #605 being cancelled at its eight-minute cap (R1-F001).
2. The baseline and assertion map are scoped to trunk, but the fixtures, helpers and consumers the plan refers to are those of the #605 tree. Work added by #605 could therefore be lost or conflict without being mapped (R1-F002).

Each fix is a short addition to the plan. Neither one reverses the stated scope.

## Findings

### R1-F001 — The completion target does not show that #614 unblocks the hosted #605 Core qualification

**Where:** The Goal and Owner lines ("Deliver #614 before resuming #48"), implementation step 4 ("Aim for at least 20% improvement in the combined C32/C19 median"), step 6, and Diagnostic sources.

**Problem:** According to the cited hold record (lines 5–11), the #605 hosted Core job was cancelled three times at its eight-minute cap. Each time it had reached only "the first 5% progress line", and "the logs do not identify an individual failing test". Against that, the plan's only quantitative goal is a ≥20% cut in the combined *local* C32/C19 median. That is about 10 s of the 27.39 s + 22.45 s local cost. Nothing in the plan:

- attributes the hosted wall time to C32/C19, or shows that the hosted run was inside or blocked on those tests when it was cancelled;
- estimates the hosted time saved, or states the hosted result #614 needs (for example, the #605-equivalent Core job finishing under the existing cap with margin);
- says what happens if #614 meets its 20% local target but a recomputed #605 still exceeds the cap.

Reaching 5% of about 1,369 tests in roughly eight minutes means the hosted run is far slower than the local full suite, or that it stalls. Either way, a 20% local cut on two files may not be enough. In that case #614 would close Completed, #48 would resume, and the hold would recur. The plan defers the production Git cost (seven root walks per mutation, `draft new` growing from 0.94 s to 3.89 s with fixture history) to separate scope. That is a reasonable split, but it makes the missing attribution more important: the hosted slowdown may come mostly from that production cost and fixture history rather than from test breadth.

**Required change:** Add a short diagnostic and acceptance link to step 1 and step 4:

- (a) Capture hosted-equivalent per-test durations for the current Core suite, using `--durations` or an equivalent on the Linux runner image or a matching container, on the #605 tree. Record the share taken by C32/C19, and where the hosted run is at the cancellation point.
- (b) State the expected hosted effect and the hosted completion criterion #614 must support.
- (c) Name the fallback if the local target is met but the projected hosted #605 Core run still exceeds the cap. For example: return to review with evidence and open the separate production or CI story before resuming #48. Do not close #614 as the fix.

If the owner intends #614 only as a partial step, the Goal line should say so, together with what else is needed before #48 can resume.

### R1-F002 — The baseline and retained-assertion map cover trunk only, while the referenced fixtures and consumers belong to the #605 tree

**Where:** Implementation branch and base (base `9ea3f126…` or later trunk; links pinned to synthetic `21ac4fb3…`), C32 prose ("Current C32 fixture" link at `21ac4fb3`), C19 link targets, step 1 ("baseline on exact trunk … record the retained assertion map before editing"), step 2 ("Keep shared helper interfaces used by C35/C38/C41/C42 and #608 intact"), and step 5.

**Problem:** The source branch starts from trunk, but every line-anchored source link points at the #605 synthetic merge. The plan itself says that tree "contains new peer evidence that can also exercise the final test shapes". The consumers to protect include #608, and C41/C42 integration was delivered through #48. Both are among the seven #605 landings (hold record line 3), so they are probably not on trunk. I could not verify this, because the source is not in this worktree. The retained-assertion map in step 1 is recorded on trunk only. Step 5 checks merge compatibility and runs the focused tests, but it does not require assertions added by #605 to `test_c32.py`, `test_c19.py` or shared helpers to appear in the map. As a result, the following can all happen:

- A #605 assertion or helper call site can be dropped during conflict resolution without being noticed.
- A trunk-only helper interface can be refactored while #605 code depends on it.
- The line ranges the boundary tables are based on can differ between the edited file (trunk) and the cited file (#605).

**Required change:** In step 1, record the assertion map and shared-helper call sites on both the trunk base and the exact #605 tree. Give the diff of C32/C19 test files and helpers between them. In step 5, require every #605-only assertion and helper consumer to map to a retained assertion, or to a documented overlap, in the prospective merged tree. Also state which tree the boundary tables were derived from.

### R1-F003 — Timing-only success is noisy, and the plan has no deterministic Git-command reduction target

**Where:** Step 4 and Diagnostic sources (31,816 and 25,554 top-level Git commands).

**Problem:** On a shared or hosted runner, a ≥20% wall-time median over three serial runs of about 50 s is close to run-to-run noise. The plan already collects Trace2 root counts, which are deterministic and are the most likely driver of hosted cost. They are recorded but not used as a criterion.

**Suggested change (non-blocking):** Add a Git top-level command count target for C32/C19, for example a reduction of at least X% at matching pytest IDs. Use it next to the timing median, so that acceptance does not depend only on wall-time noise.

## Required changes

1. R1-F001: Add hosted attribution for the C32/C19 share at the #605 cancellation point. State the hosted completion criterion #614 supports, and name the fallback if the local target is met but the projected hosted #605 Core run still exceeds the cap. Alternatively, restate the Goal as an explicit partial step and say what else is needed before #48 resumes.
2. R1-F002: Record the assertion map and helper consumers on both the trunk base and the exact #605 tree. Make step 5 require every #605-only assertion and consumer to map in the prospective merged tree. State which tree the boundary tables describe.

## Optional suggestions

1. R1-F003: Add a deterministic Trace2 Git-command reduction target next to the wall-time median.
2. The C32 row on capture predicate and stale/failing ordering leaves open whether to keep a real failure witness ("Keep a real failure witness if it proves distinct ordering"). Require the result of that comparison to be recorded in the assertion map, so the decision appears in the review evidence.
3. Step 4 should state that the consolidated Core collection must still meet the 92% floor and the strict `100 × integration < 8 × total` share after integration cases move to unit cases. That is, it should state the expected direction of both counts, not only record them.
4. The P1/S estimate of four agent-hours seems low for two refactors, a prospective #605 merge proof, separate hosted CI, and independent source review. Consider re-estimating, or confirm that hosted CI waits are excluded from agent-hours.

## Decision

revisions-requested
