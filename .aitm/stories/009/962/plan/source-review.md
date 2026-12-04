# Exact scheduled shadow filesystem review

- PR #999, base `0a73ad743086019ff1207825dd8c9ceea0ae47df`, head `8d3f8b2662002d57178e3e8710a9e70b0bb7e273`, tree `909c36448c8d97e99fa1d18ab010512247eb5bf9`, binary diff SHA-256 `fa780518f1196a15dc7fcc795885a998d7d24822c0408ae49f6a88c2a31ddf25`.
- Independent and Claude Sonnet 4.6 cross-provider reviews PASS. Sixteen exact offline cases preserve distinct trusted controls and local policy, strict custody and artifact validation, ordered input, compact ASCII-safe JSON receipt bytes and original default encoding. Malformed input does not replace the existing receipt. Four legacy rows retired through two narrow filesystem operations.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47318117478) and [Core CI](https://github.com/kburson/aitm/actions/runs/47318117326) passed. Trusted verifier subject digest `85bbfbf3650de15a81f761436df031e8d0f2930db19e04312969071a410dc2c7`.
