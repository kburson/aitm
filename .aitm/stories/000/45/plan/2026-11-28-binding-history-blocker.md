# C38 pickup blocker

The C38 [Planning](2026-11-28-planning-admission.md) and [Dev](2026-11-28-dev-admission.md) checkpoints are published. The exact starting source is EP13 integration landing `298467edb41cba639faa6f9283c5351fd0b4c4a9`. [PR #607](https://github.com/kburson/aitm/pull/607) remains draft at its tree-identical resource commit. This is a manual coordinator observation. Runtime transition and implementation clock are both false.

The [accepted Core design](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/design/core-design.md#L496-L500) requires independence from every implementing session associated with the reviewed attempt and source. The [C38 plan](../../2/plan/core-implementation-plan.md#c38-source-review-evidence-and-effective-pass-activation) consumes the authoritative binding-history participant set through the delivered C73 validator. The current installed binding operation does not provide complete retained history for that set.

A disposable regression probe used the delivered C32 attempt fixture and invoked the installed `aitm bind --implementation --recover` command on the same worktree and source with a second implementing session. The locked non-editable Python 3.13.9 test passed in 5.30 seconds. It observed these facts.

- The first session `writer` held generation 1. Recovery succeeded for `second-implementer` at generation 2 with the same attempt and source.
- Both the clone-local authority returned by `Workspace.lookup` and the same-worktree observation contained only the second session after recovery.
- The planning ref and the story event stream were byte-identical before and after recovery. There was no `core.session.started` fact for the first session.
- The recovery receipt contained binding ID, generation and removed path names. It carried no retired session identity.

[Binding lookup and persistence](https://github.com/kburson/aitm/blob/298467edb41cba639faa6f9283c5351fd0b4c4a9/packages/aitm-core/src/aitm_core/store/workspace.py#L187-L255) and [recovery export and replacement](https://github.com/kburson/aitm/blob/298467edb41cba639faa6f9283c5351fd0b4c4a9/packages/aitm-core/src/aitm_core/store/workspace.py#L608-L650) explain the observed loss. The pinned product source has event schemas and reducers for session starts and ends, but no installed binding producer appends those events.

Allowing the current holder or review envelope to stand in for the complete set could admit an earlier implementer as the independent reviewer. A fixture-supplied set can exercise the validator, but cannot establish this installed contract. The accepted C38 touched paths consume binding history and do not own binding custody. Resolving the blocker requires a reviewed cross-child adjustment that assigns a durable binding-history producer, defines fail-closed behavior for previously lost history, and makes the proof consumable by #45. The remaining EP13 order is held at #45.
