# Response to Claude’s #637 installer test review

Claude Opus 5.5 reviewed `249b9c7e`. The test-only response is commit `fbed5040c50ab20dafb4f2e5b0aaa67acb05c2d2`.

| Finding | Resolution |
| --- | --- |
| B1 | Activation and recovery simulate loss of the service lease before stop and before journal deletion, and loss of the journal directory before clear. The tests verify which effects were prevented and preserve journal bytes. Prune refuses a mismatched job before pinning and requires the operation lease and backup bundle to remain valid after artifact verification. |
| B2 | The activation spy verifies the currently owned registration is authorized for inspect and stop, including an upgrade with a loaded prior service. The stop and uninstall tests verify that same argument, and the absent and dry-run cases forbid stop. |
| R1 | The writer tests use a stateful project guard. A busy local lease must release it before waiting or trying again, and the exact deadline propagates the original refusal. |
| R2 | Pilot dry-run tests require one isolated version probe with the expected command, environment, and timeout. Extra process requests fail immediately. |
| R3 | Runtime surface tests independently reject an extra top-level file, a second executable entry, and a `lib64` symlink. The site-packages case remains. |
| Optional | The simulated stop now disables respawn and a successful simulated start enables it. Recovery verifies restoration of the recorded state. Prune checks initial containment before reading the retained wheel and before injecting relocation. Runtime cleanup uses exact directory inventories. A nonprivate registration stage is rejected and cleaned up. The lifecycle module fails on unstubbed process or lease and pin operations. |

All **252 installer unit tests** passed on each of macOS arm64 and Linux arm64. Coverage recorded only `install.py`: 701/701 lines and 244/244 branch exits on both. All **17 isolated regression controls** failed their designated test. The existing catalog rows remain, 15 portable fast-unit cases were added, and production source is unchanged.

## Follow-up to Claude’s passing re-review

Commit `a0b91406667d9ad6436dadeb22aeaa82d198a702` addresses the remaining non-blocking notes. The activation matrix covers an upgrade with either a running or stopped prior registration. The custody fake detects lease loss after actual recorded start instead of counting checks. The pilot dry-run still requires one isolated interpreter probe and leaves literal probe-program verification to the dedicated runtime tests. A source diff confirmed that the installer is identical.

The updated browser report covers **253 installer unit tests on each platform**, and still shows **701/701 lines and 244/244 branch exits**. The stopped-prior scenario catches an eighteenth mutation that would record an absent job as loaded. The final catalog has 16 new fast-unit cases relative to the reviewed baseline. All existing node IDs and classifications are preserved.

Claude Opus 5.5 confirmed the PASS on `a0b91406`. The dedicated runtime test `test_pinned_interpreter_uses_isolated_process_and_checks_output` still asserts the literal probe source including the version, non-venv and isolation guards.
