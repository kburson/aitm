# Exact CI path-map filesystem review

- PR #1013, base `b0af6e5060213ab74de28d7a397f7a4b8bca75b7`, head `4785b0064c2a627d55fb29b345a331f976e67ce2`, tree `f6706f7c373c5806e096ef14e487209c6dd1470f`, exact binary SHA-256 `cb869433e22a80b516d034df128015dd57e134b2b4376b81b7d7222090b13d11`.
- Independent and cross-provider reviews PASS. All 23 path-map tests match the catalog. The copied trusted selector loads under both isolated modes. UTF-8, universal newlines, sequence of map and mode inputs, full fallback on untrusted map, and missing or malformed mode input refusal are preserved. Three legacy reads moved to one exact filesystem owner.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47329074825) and [Core CI](https://github.com/kburson/aitm/actions/runs/47329074777) passed. Trusted exact tree subject digest `a70842f2be2653ccf230645384de689cbe44b10ca6856a6cc8c4ed68447dee22`.
