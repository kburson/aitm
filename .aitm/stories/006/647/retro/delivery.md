# Native interface guard delivery

**Linked PR [#708](https://github.com/kburson/aitm/pull/708).** Direct trunk merge `dab04e8f3f24d58820fab97978d2baff9c2f7edc` with tree `5c7cd5b974facb713ab6b72725cbcca48698611c`. The ordered parents and landed tree match the [reviewed candidate](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

The guard detects recognizable native filesystem, SQLite and process calls. Independently reproducing the initial trusted-base scan yielded 453 filesystem, 48 process and nine SQLite legacy sites. The existing Git, GitHub and HTTP baseline cannot grow. The scanner's scope is statically recognizable call sites.

The exact candidate passed authenticated CI and Core CI. Local checks used the locked macOS environment and deterministic fixtures. The Core qualification cases reject a fake or replay runtime and weaker lane evidence. They do not require a live external service.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47026009123) · [Core CI](https://github.com/kburson/aitm/actions/runs/47026009118) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47026702684)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex author and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
