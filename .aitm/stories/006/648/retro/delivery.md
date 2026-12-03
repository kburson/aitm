# Core pinned Git reads delivery

**Linked PR [#709](https://github.com/kburson/aitm/pull/709).** Direct trunk merge `c003518a368367c2af3d6e93ca4457f575649942` with tree `bf16ddbac403804b395f7902cedd86d15c99b4ce`. The ordered parents and landed tree match the [independent source review](../plan/source-review.md) and [trusted verification receipt](trusted-verifier.json).

Core repository reads accept an absolute Git executable and copied environment overrides. Default Git selection, explicit index precedence, process seam and replacement-ref isolation are preserved. The native fixture proved exact commit and tree, binary readback and missing data. On macOS the reviewer observed seven starts for the new pinned witness and eight for the existing linked-worktree witness with Git 2.42.1. Hosted Ubuntu qualified the exact candidate using the installed CI Git. Additional Git versions are covered by the planned matrix qualification.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47026835172) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47027660734)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
