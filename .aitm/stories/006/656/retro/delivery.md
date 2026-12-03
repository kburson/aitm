# Trusted CI Git read delivery

**Linked PR [#718](https://github.com/kburson/aitm/pull/718).** Direct trunk merge `6ce1e567442a4975c013ac5e6ba221cc4b7883c2` with tree `084be510abf0177f84b29c1ebb5a3cf4e1e6d768`. The ordered parents and landed tree match the [independent review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

Trusted CI uses a selectable offline Git read adapter for exact tree, tracked paths and checkout identity. The copied base selector still runs standalone, now in isolated Python. Before and after selector outputs matched when run against the same pinned objects and changed-list data. Git and Python override tests stayed within the intended runtime boundaries. The actual shim-free macOS Git witness used nine direct starts and no descendants.

Hosted candidate and exact landing CI passed. The existing shell bootstrap requests and policy/signature checks retain their existing authority.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47033119607) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47033841230)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
