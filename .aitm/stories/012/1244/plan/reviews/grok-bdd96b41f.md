# #1244 · Grok 4.7 source review of bdd96b41f

Independent CLI review with grok-4.7-build. Session `01a28703-2604-7c63-bbd6-144371e937e7`. Request SHA-256 `8fac8d85dba4ac31ed1c7be2406e136629b27405acb0568fa956755ee45688e0`.

REQUEST_CHANGES

1. `tools/qualification/self_adoption.py` (`inspect_install`) does not prove the shipped workflow places all 14 IDs in both placements. `onEnter` is checked on `WORKFLOW`, but the `onExit` pass rewrites `states[-1]["onEnter"]` and `states[-2]["onExit"].extend(ids)` before `validate_profile`. Assert both placements on the unmodified profile (version 1, all 14 IDs). Do not inject hooks.

2. Unchanged Usage data is not shown, and the sandbox restore runs the live launcher. Usage is only a macOS path glob stored in `previous.json` / `manifest.json`. After `rehearsal`, `run(root / "aitm", "--help")` follows `launchers["aitm"]` to `~/.local/bin`. Record a content digest of those Usage roots before any subprocess and require the same digest after. Point the scratch “old” launcher at a sandbox copy, not the real CLI.

3. `tools/ci/tests/test_self_adoption.py` never ties the failure gates to “no launcher change.” `test_verification` only checks that `verify` raises for interpreter, provider `!= 0.2.0`, a module path outside site, and a hash mismatch. It does not run the build/install sequence, and `test_interruption` always ends in a successful restore. Drive one path that fails closed (missing hash, bad interpreter, non-installed import, bad provider, failed install) and assert the scratch launcher is untouched, then keep the existing interrupt-and-restore case.
