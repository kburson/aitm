# Exact verification run filesystem review

- PR #1010, base `3182d990f6a72874eff0b684a17ddea83ee9b0f7`, head `03fb5d2c4a62441cb149042e4f79b2c7a584751f`, tree `fa4ad67d2816c1b6f017746b9e176da3087917e3`, binary patch SHA-256 `782ccd0f697a518b32bad05fa255e0857d62272f4490456d30dfb6b6983bc335`.
- Independent and cross-provider reviews PASS, including 36 focused cases. Linux fixture observed 0750 ancestors, 0700 run and 0640 manifest under umask 027, exact digest and bytes, and exclusive duplicate refusal. The same explicit directory requests and umask application remain. The retained and synced manifest precedes the atomic receipt. Three legacy filesystem rows retired.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47327118457) and [Core CI](https://github.com/kburson/aitm/actions/runs/47327119805) passed. Trusted subject digest `1ec7e3891b10b55096d8eddf6410f04fe6173956caa251b88f0c760764d2d90a`.
