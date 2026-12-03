# External call guard delivery

**Linked PR [#707](https://github.com/kburson/aitm/pull/707).** Direct trunk merge be6d2b1d745c728f44737edd22a7be0ac17ccd35. The ordered parents and landed tree match the [reviewed candidate](../plan/source-review.md) and the [trusted verifier receipt](trusted-verifier.json).

The file-checking lane now detects recognizable raw Git, GitHub CLI and HTTP operations. It compares the legacy multiset with the trusted base to prevent growth and retires stale entries. The admitted initial policy covers 187 legacy occurrences, one exact adapter boundary, and nine exact runner sites. Dynamic calls remain an independent review concern.

All 58 file-check tests passed locally in the locked Usage environment. Fourteen new focused tests cover cases including aliased and annotated command input, lexical HTTP receiver binding, nested shell, and move detection in Make and workflow steps. Exact first-deploy policy and workflow lint passed. Authenticated PR and Core CI passed, and the trunk push checks passed on this exact merge.

[PR CI](https://github.com/kburson/aitm/actions/runs/47023809786) · [Core CI](https://github.com/kburson/aitm/actions/runs/47023809772) · [Trunk CI](https://github.com/kburson/aitm/actions/runs/47024517753)

## Agent Cost

| Activity | Active effort | Cached input tokens | New input tokens | Output tokens | Billing |
| --- | --- | --- | --- | --- | --- |
| Codex author and delivery | Unknown | Unknown | Unknown | Unknown | Unknown |
| Independent source review | Unknown | Unknown | Unknown | Unknown | Unknown |

No story-bounded token or elapsed effort receipt was available.
