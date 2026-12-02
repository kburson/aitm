**PASS still applies; no blocking issue.** This range changes only the two test files, and each note is addressed.

1. **Stopped-prior upgrade: addressed.** `upgrade-stopped-prior` restores `was_loaded=False` with `previous=_PRIOR_PLIST`, `backup_id` still set and status `upgraded`. The existing ids are kept, and 252 → 253 tests matches one added case.
2. **Disabled-state effects: addressed.** Nothing in `fbed5040..a0b91406` touches production code. The `prior_disabled`-only expectation still reflects unchanged production behavior.
3. **Brittle coupling: addressed, with one tradeoff.**
   - **`before-clear` gate.** It now raises once a `start` effect is recorded, so it no longer depends on how many checks run before stop. It still proves the custody check sits between start and clear, because the swap is asserted and `("clear",)` is asserted absent. One strictness is gone: an extra `guard.check` before stop no longer fails via `StopIteration`. That was an intentional robustness trade and is fine.
   - **Dry-run probe.** The test now pins only the argv shape (`python -I -S -B -c <src>`), env and timeout. The probe source is no longer checked here. That is acceptable if another unit test asserts the probe's contents (version ≥ 3.13, non-venv, isolated/no_site). If none does, a weakened probe would go unnoticed, which is non-blocking but worth a quick check.

The 253-test run and the 701/701-line and 244/244-branch coverage figures are your results, not ones I reproduced.
