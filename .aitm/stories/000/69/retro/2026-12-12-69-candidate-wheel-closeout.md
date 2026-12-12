# #69 exact candidate-wheel qualification

PR #1155 landed on `codex/491-integration` at `55a0428a4c10cdd35fbaf622e08435a40f6d82ae`. Independent source review and the trusted immediate-parent verifier accepted the exact candidate `c9b24b4da65c6b82062f8623481dcadfa93c2441` with tree `c8e67116fdd09f8562cb8c18f05065a0983a86d2`. [Merged PR](https://github.com/kburson/aitm/pull/1155) · [Exact source review](https://github.com/kburson/aitm/blob/6d2560dbe8811b60f16ebd24024d4e80c3fe0a53/.aitm/stories/000/69/plan/reviews/2026-12-12-69-exact-source-review.md) · [Ordinary exact CI](https://github.com/kburson/aitm/actions/runs/49023670402/attempts/1)

One Linux-built wheel from tested commit `29942f35b58d911a4d09a884757c84eb7390c0d0` was supplied to both hosted platforms and the named reference laptop. Wheel SHA-256 is `8b326e5cffce1509dc420e9ec9de81ddb943a3581b7d5ffac6d119a00d5c9f4c`. The artifact, pinned requirements, copied harness, and shared suite manifest matched across all three reports. Both hosted jobs completed the full installed native suites. The reference laptop completed the timing, containment, pinned C51 history and installed smoke checks. Those reference groups ran together in a verified fresh consumer using the original pinned planning history. [Hosted C59 matrix](https://github.com/kburson/aitm/actions/runs/49023670441) · [Artifact and report identities](2026-12-12-69-candidate-wheel-qualification.json)

The reference laptop ran all 4,261 guarded tests in every measured eight-worker sample. The median was 6.977 seconds and the maximum was 7.309 seconds. Each transition evaluation plus commit and all warm-read medians passed the approved limits.

This receipt qualifies the candidate artifact for #70's handoff. Publication and exact published-wheel qualification are governed under #72. The #69 tracker Actual remains blank because complete story delivery timing is unavailable.

## Agent Cost

| Evidence coverage | Cached input | New input | Output | Verified billed USD |
| --- | ---: | ---: | ---: | ---: |
| #69 delivery turns | Unknown | Unknown | Unknown | Unknown |
