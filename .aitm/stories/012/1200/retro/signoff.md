## 2026-12-16 · #1200 implementation retrospective and signoff

**Agent** Codex worker `metrics1200`, implementation owner for #1200.
**Attempt** Final correction after review 5, delivered through [PR #1212](https://github.com/kburson/aitm/pull/1212).
**Verdict** PASS with high confidence for the versioned contract and compatibility scope.

I verified locally that `origin/trunk` at `8d3c1f322ab745d3722d93552fe0c1c84eab9b39` has first parent `870a499af9562c4242d9a0b172f2930bcf4d0ab2` and second parent equal to the reviewed head `f7fca23dc46f8ba72248e6c5a77cb5734143418f`. Both the reviewed head and delivered merge have tree `58b355e2f1f70b5fc88b8c3708117faf7c456d41`. The tree diff is empty. The coordinator recorded merge at 16:02:49 UTC. The saved check rollup for this head contains 29 successes and five skips. I read the independent Claude Sonnet 5.5 PASS. That source review was separate from CI and native GitHub approval.

### Outcome and evidence

Core now defines the immutable v2 report, adapter records, host ports, canonical bytes and independent scope and digest pins. The contract preserves additive Delivery v1 semantics. Golden cases demonstrate six agent-hours across six, three and one delivery hours. The final local run passed 164 focused cases and 4,510 isolated Core unit tests. Metrics coverage was 97.16% statements and 95.97% branches. Whole Core measured 85.40% and 76.89%. Ruff, formatting and locked file checks passed.

### Misses and lessons

My initial Core test imported dashboard tooling that was absent from the installed package. I moved the projection proof to the dashboard and kept a literal v1 rejection in Core. I also missed Markdown heading lint and initially accepted contradictory exclusions, different clock populations and unsupported partial durations. The final contract requires a single inclusive clock with explicit verified exclusions, bounds effort and overlap, and preserves missing pickup as a gap. Repeated genesis concerns were disproven by the explicit-null round trip and omitted-key rejection.

For future changes, run the installed consumer and locked file checks before handoff. Exercise contradictory combinations of individually valid fields, missing endpoints and omitted rows before requesting review. Keep source authentication and reducer proof with their consuming stories. This signoff covers no live enrollment, board rollout, estimator activation or epic qualification.

### Partial timing

All times are UTC on 2026-12-16. My observed work windows, including concurrent tool waits, were 12:44:52–12:51:29, 12:52:42–12:53:07, 12:56:28–12:57:22, 13:58:55–14:00:07, 15:01:57–15:03:30, 15:23:06–15:26:35 and 15:42:58–15:44:35. The earlier candidate's local wheel ran 12:57:14–13:47:53, mostly unattended after 12:57:22 with intermittent status checks. Signoff verification began 16:03:05. These are partial observations. They do not establish continuous engagement, exact agent-hours, or an independent delivery acknowledgment.
