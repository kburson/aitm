# Exact retained publication ref review and disposition

Independent and cross-provider reviews passed PR #927 exact tree
`b761053a0859e33f8ddcef8caa32bd5320353e06`. The delegated disposition
accepts that tree. Exact patch SHA-256
`ae88e0155657701fe82d8cb641b8a79b155ff6229bd7a85c3787364b4c8dae20`.
Selected Git preserves native create-only flags, hash width, exact
readback, and conflict/missing errors. Full local Core passed 1,927
cases with one expected host skip. The native smoke confirmed
idempotent retry and refusal of competing object replacement.

[Signed CI](https://github.com/kburson/aitm/actions/runs/47295091005)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47295090911)
passed. One legacy Git row retired with its associated raw create
selected as well.
