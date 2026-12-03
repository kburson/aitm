# Board GraphQL read delivery

**Linked PR [#723](https://github.com/kburson/aitm/pull/723).** Direct trunk merge `17b8ac81423cc8145625f75bd056bfbb5afc38ac` with tree `95eec119ae258bc5238d473565e90ca3aea10e42`. The ordered parents and landed tree match the [independent source review](../plan/source-review.md) and [trusted verifier](trusted-verifier.json).

The board planning ref, issue fields and dependency relationships use typed bounded GraphQL reads. The adapter refuses malformed identity, incomplete fields, count drift, repeated or contradictory cursors and late results. Parent/dependent orientation stays in board projection. The supported Python grammar and existing authenticated, read-only board CI route are preserved. Write authority follows the existing path and is covered by the separate mutation story.

[Candidate CI](https://github.com/kburson/aitm/actions/runs/47034010521) · [Read-only board check](https://github.com/kburson/aitm/actions/runs/47034010562) · [Exact trunk CI](https://github.com/kburson/aitm/actions/runs/47034821654)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex implementation and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

The available records do not establish story-attributed effort or tokens for these activities.
