# #1248 · Grok 4.7 source review of 18e1c631b

Independent CLI review with grok-4.7-build. Session `01a28778-52e4-7570-bc00-c85a69af3af4`. Request SHA-256 `9512628f2485c6a27829e96d5f4e136e939a912320dc36b4347b7db273bc1e52`.

ACCEPT.

The policy selection is fail-closed and unlayered. `aitm.user.toml`, then `aitm.default.toml`, then `.aitm.toml` share one resolver. An invalid or non-regular higher path raises `PolicyUnavailable` before any lower file is read. The same bytes at a higher path get a distinct selection digest. Setup, migration, verification, recovery, and adoption use that resolver. Both committed profiles parse to the same document and the Done `onEnter` list covers all 14 checks. The user file wins in an isolated tree, and removing it selects the default. The terminal path stays session-scoped. It denies AITM and Project 24 writes. It probes a pending or timed-out operation instead of resending, and it keeps linked closure off unless an isolated pilot is authorized.
