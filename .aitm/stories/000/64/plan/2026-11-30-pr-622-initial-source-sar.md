# Independent source SAR for #622

Grok 4.7 reviewed the complete exact candidate after readiness in one read-only call with zero tool calls. The submitted bytes and complete response match the transcript.

FAIL
PR #622
base `9f1a5395d1aa726d50b5bb6f96861f46054e67cf`
head `3a34d7ce2c60aa09125e0f1a5e0cafd68c888df3`
merge `ed391ed6fd75b85af78dce1201dd4f8484340d35`
tree `02248b9143625155ce83b96cfe62d31961f569c4`
ordered parents `9f1a5395d1aa726d50b5bb6f96861f46054e67cf`, `3a34d7ce2c60aa09125e0f1a5e0cafd68c888df3`

The committed-policy command and init-step path is real: `aitm fixture probe` and `aitm init` are exercised through the installed CLI in `packages/aitm-core/tests/integration/test_c63.py`, disabled policy does not call those factories, and the unit tests cover missing, incompatible, version, placement, manifest mismatch, reserved route `init`, and command-factory laziness. Hosted CI run `46430586082` and Core CI run `46430586206` both started at `2026-11-30T13:39:19Z`, attempt 1, with every listed job `SUCCESS`. The verifier passed the same base, head, merge, and tree at `2026-11-30T13:43:43.880884+00:00`. Readiness on that merge is `2026-11-30T13:43:50Z`. `reviewed_tree` is null. Per-case integration durations are not in the packet, so no case is flagged over ten seconds and no case duration is known.

Provider binding does not implement the admitted contract. In `_ready`, a required name outside `{"local", "none"}` with an enabled registration and a factory is applied only for `init_git_host`, and only when `planning_remote is not None`. `backlog_factory` is never called and never stored on `init_provider`. A present backlog extension therefore falls through: it is not an `unavailable` entry, then `_readiness` records `init_provider` as unavailable because the port is still unset. On the `--local` path the integration test uses, a present githost factory is also dropped and, unlike a missing name, does not become pending. The fixture's `Provider` is never constructed. The only provider proof is githost `missing`, which is reported unavailable and does not run the init step. That misses "preserve provider effects in the admitted existing adapters" and the requirement that a selected provider is applied while a missing one stays unavailable.

`validate_mounted_registry` only constructs `ExtensionWriteAuthorizer` and checks reserved CLI names for `registry.ordered`. No installed-route test sends an owned or colliding write through `mutate`. The shared sentinel set also treats backlog `none` and githost `local` as already satisfied.

Fix the `_ready` branch so each required slot invokes only its own factory, assigns `init_provider` or `init_git_host`, and leaves the port pending only when the committed extension is missing, disabled, incompatible, or has no factory. Add an installed-init proof that an enabled factory runs once, a disabled one does not, and a missing owner or provider stays unavailable and unapplied.

REVIEW COMPLETE
