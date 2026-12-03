# Re-review: #639 provision unit tests

The patch fixes all three blocking issues and addresses each optional note. I found no new regressions.

## Blocking fixes

- **B1: confirmed.** The `different-receipt` state returns a `PreparedEnvironment` whose `inventory_digest` differs, while the directory and identity both match.
  - Under the mutant `_cached(...) is not None` (`provision.py:476`), that state would return `ready`. The test expects `stale`, so the mutant is now killed.
- **B2: confirmed.** `test_lock_rejects_a_later_wheel_without_a_hash` puts a valid first wheel ahead of a hashless second one, under both `registry` and `url` sources.
  - The `any`→`all` mutant and the `wheels[0]`-only mutant would each admit that lock, so both are killed.
  - The `long-hash` case also kills `fullmatch`→`match`.
- **B3: confirmed.** The `copy_installer` side effect now creates `uv-cache/wheel`, and the sync stub checks that the file exists when `offline`.
  - Deleting `not offline_only and` at `provision.py:535` would make `installer_cache.is_dir()` true and call `_relocate_installer`. `unit._relocate_installer.assert_not_called()` catches that.
  - The publish-path list and the preserved marker text pin down the rest of the contract.

## Optional items

- **O1:** `_tools` is fenced with `pytest.fail`. Moving it before the applicability check now fails on every machine.
- **O2:** `GitCommandError` and `CalledProcessError` from `identify` are asserted for both `provision` (`unavailable`) and `validate` (`stale`). Narrowing either exception tuple is killed.
- **O3:** Each predicate is now killed separately.
  - `wrong-parent` (root `python` → interpreter) kills dropping the `parent == "bin"` check.
  - `wrong-name` (`bin/other` → interpreter) kills dropping `startswith("python")`.
- **O4:** Owner, group and other write bits run against both a directory and a file, which covers the directory and file mask branches in `_inventory`.
- **O5:** Covered by the long-hash and uppercase-hash cases.
- **O6:** The `["schema"]` lookup on the published dict raises `KeyError` if `by_alias` is dropped.
- **O7:** The test now uses `captured.source_directory`.
- **O8:** Tool-discovery patches are scoped to a `monkeypatch.context()` around the call under test. They no longer leak into later setup.
- **O9:** Accepted as POSIX-only, which matches production's lazy `fcntl` import inside `_lock`.

**PASS**
