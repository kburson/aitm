# Independent source SAR for #622

Grok 4.7 reviewed the complete exact candidate after readiness in one read-only call with zero tool calls. The submitted bytes and complete response match the transcript.

PASS
PR #622
base `9f1a5395d1aa726d50b5bb6f96861f46054e67cf`
head `108d132183f3916b0da1686da4048153ca06a304`
merge `76833a7831be8b5112a2da526abf7ac7a9f3084c`
tree `ad49c3ef34a611eb5161112af126f37aac820a93`
ordered parents `9f1a5395d1aa726d50b5bb6f96861f46054e67cf`, `108d132183f3916b0da1686da4048153ca06a304`

The recovery closes the prior source hold. `_init_provider_ports` binds `backlog_factory` only to `init_provider` and `githost_factory` only to `init_git_host`, treats Core defaults as `backlog=local` and `githost=none`, and leaves a required name pending when it is missing, disabled, incompatible, or has no factory. Factory exceptions stay unapplied. `_readiness` then calls `initialize` only on the bound backlog adapter. With no planning remote, a bound host is constructed and `protect_branch` is not called. `run_provider_init` runs only enabled init steps.

The installed route is the real CLI. `packages/aitm-core/tests/integration/test_c63.py` builds one wheel, installs it with `uv pip install --target`, and invokes `aitm` with that target on `PYTHONPATH`. Disabled committed policy leaves command, init, host, and backlog markers absent. An uncommitted enablement is reported disabled and does not run the probe. After commit, init records the init-step and host-factory effects, and `aitm fixture probe` completes an owned `.aitm/stories/000/9/fixture/*` write through `mutate` while refusing `.aitm/README.md`. A fresh clone commits `backlog=fixture` and shows one factory plus one `initialize`. A committed missing host stays `init_git_host` pending, with no init or host marker. Unit tests cover discovery status, untyped and mismatched manifests, reserved route `init`, command-factory laziness, capability version and placement, and disabled factories for both init slots.

Hosted CI run `46433149709` and Core CI run `46433149578` both started at `2026-11-30T13:54:18Z`, attempt 1, and every listed job completed `SUCCESS`. The verifier passed this base, head, merge, and tree at `2026-11-30T13:58:45.653199+00:00`. Readiness timeline items are `2026-11-30T13:43:50Z` and `2026-11-30T13:59:02Z`. `reviewed_tree` is null. The packet reports 4.589 seconds including setup and teardown for the one new hosted C63 integration node, so no hosted case is flagged over ten seconds. The stated local 11.30 second warning has no hosted per-case duration attached. No engagement, tool, idle, or owner wait has independently observed endpoints here.

REVIEW COMPLETE
