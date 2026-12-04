# Exact isolated delivery object review

- PR #997, base `b2b237a59c01bb8c018ea1aedfc2ec8eced94f6b`, head `2bd64c6f2b3df0b5f29887148d13d3225053f90a`, tree `004a99168dd437efb2fa4890dfa6111bd20a9bd8`. Exact binary patch SHA-256 `c80876702f07c1f2b25ff8536e3e6e066d7fe2add5615e825c986f752397daac`.
- Independent and Claude Sonnet 4.6 reviews PASS. Both Git formats passed native disposable isolation with the selected profile, source objects visible through an alternate, scratch writes confined, and cleanup verified. Forty-one focused fake tests passed. Native argv, path decoding and alternate write bytes preserved.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47316381933) and [Core CI](https://github.com/kburson/aitm/actions/runs/47316381896) passed. Trusted verifier subject digest `553748b25a7290b5b670800d5d7b79f07cfde0a0762e0db6145f6400639c26bc`.
