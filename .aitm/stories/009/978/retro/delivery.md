# Delivery sign-off

[Linked PR #1011](https://github.com/kburson/aitm/pull/1011) delivered trunk `ad6eb5b1121f94274f33376c2a8b54751b1daed5`
with exact tree `5fbebe8ddf81707bbdb5e5676d546342f16ea366`. Independent and cross-provider reviews, signed
candidate CI, the trusted verifier, and [exact trunk Linux CI](https://github.com/kburson/aitm/actions/runs/47328418431)
passed. Bounded pilot input removed two legacy filesystem rows through existing exact private filesystem operations. Inert Linux checked the exact size bound, ACL/descriptor order and closure on success or refusal.

## Agent Cost

| Scope | Cached input | New input | Output | Turn elapsed | Coverage |
| --- | ---: | ---: | ---: | ---: | --- |
| Cross-provider review | 19,696 | 5,726 | 5,498 | 79.729 s | Dedicated review receipt |
| Implementation, independent review and delivery | Unknown | Unknown | Unknown | Unknown | Shared attribution unavailable |

Actual is **0.0221 observed agent-hours (Partial)**. New input includes
cache creation. Billed cost is unknown.
