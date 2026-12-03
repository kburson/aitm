# Delivery sign-off

- PR #726 at reviewed exact base `0c5b76ad8e56dced6639ff5db9efd89143981296` and head `1636b049b099969c52ae72e02d156f2228de1dbb`. Landed as `b321c9e79f5f2b281ad3da78b08407ddcc9e50c9` with tree `0adc9572610935ec0887e0074c31c7b0c8c71d28`.
- Signed candidate CI run 47040134027, exact Core tests, Linux containment and the exact [trunk run](https://github.com/kburson/aitm/actions/runs/47040705109) passed.
- POSIX state filesystem proof covered competing external process lock exclusion/release, exact append and publication bytes, persisted malformed/foreign targets, injected fsync failure and symlink preservation. Darwin and Linux POSIX proofs passed. Workflow decisions, fences and journal recovery use fakes. The integration with prior G02 typed ref and G03 typed remote adapters was retained and exercised locally.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | --- | --- | --- | --- | --- |
| Implementation, review and delivery | Unknown | Unknown | Unknown | Unknown | No isolated per-turn telemetry or implementation clock was recovered for this sign-off. |
