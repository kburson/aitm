# Rehearse a private AITM build on macOS

From the root of a clean, trusted local checkout at the reviewed commit, use Python 3.13 and uv with access to pinned build requirements. Keep the previous working aitm launcher in ~/.local/bin.

```sh
uv run --locked --python 3.13 python tools/qualification/self_adoption.py
```

Each run creates a private directory under `~/.local/share/aitm/project-builds/<commit>`. Record the printed path privately. A successful run leaves manifest.json with the commit and tree, wheel hashes, dependency inventory, interpreter and imports, previous launchers and Usage roots. Keep it local. The probe validates the shipped Done entry workflow and both supported registry placements and exercises CLI startup. The simulated interruption and restore touch only scratch symlinks. There is no live activation. Disregard any incomplete directory without a manifest and repeat from a clean checkout.

## Qualify the local input reader

Use this Python entry point only for an approved read of the existing project. No CLI route, lifecycle action or installation is required. The selected GitHub CLI account can have write access. The reader restricts the calls it makes. It does not grant, revoke or narrow the underlying login.

Keep an independently reviewed selection outside the checkout. Pin the manifest SHA-256, private interpreter and sibling aitm launcher digests from the private build, the reviewed GitHub CLI executable digest, its authorized login home and numeric account ID. Check the build revision and tree against the reviewed source. Do not derive expected values from the runtime being tested. Select a clean checkout with literal local trunk and planning heads matching GitHub, and a candidate based on that trunk. Keep the policy UUID, repository ID, project item ID and each issue number and database ID distinct.

Run a private harness from a neutral directory with the selected venv's absolute Python executable and isolated flags `-I -B`. The following illustrates the input from that reviewed selection. Path variables are absolute Path objects. No tokens belong in the harness.

```python
from aitm_core.local_checks.inputs import Build, Selection
from aitm_github.local_inputs import Access, Key, observe_installed

build = Build(manifest, manifest_sha256, interpreter_sha256, launcher_sha256)
selection = Selection(checkout, build, project_uuid, repository_id, trunk,
                      planning, candidate, candidate_tree)
access = Access(gh, gh_sha256, login_home, actor_id, repository_id, item_id,
                Key(1, parent_id), Key(1239, issue_id), Key(1240, dependent_id))
observation = observe_installed(selection, access)
```

Compare two independent processes with the reviewed coordinates and both directions of each relationship. Require 15 fixed GET invocations per observation. Check the account at both ends, the five Project 24 values, issue body and acceptance digests and Git heads. The 60-second single-use deadline applies only to the reader. An absent login, partial page, unavailable input or conflict stops qualification. Check missing-login behavior separately. Exercise rejected writes only against a double. Preserve private evidence, including unchanged refs and absence of new anchors. Never log raw bodies or credentials. This check alone cannot establish acceptance, delivery or readiness to close.

## Resolve the existing story

Pass only the fresh observation above to `aitm_core.local_checks.resolve.resolve(observation)`. The installed reader verifies the hosted roles in both directions. Core compares those roles with committed v0 records, checks the target scope and five board values, and returns immutable pins. Parent and dependent records supply relationship evidence. Only the target supplies the acceptance criteria for this check.

Stop on a conflict or unavailable input. A missing reverse hint leaves the declared dependency intact and blocks resolution. On `ReviewRequired`, show every reason and fingerprint for independent review. The parent draft with no story number and the historical rank in issue prose each need separate review. Check the draft against graduation and the original rank against planning history and the current board. Never copy a live exception directly into the acknowledgement argument.

For an approved rehearsal only, pass a tuple of independently reviewed `Difference(reason, fingerprint)` values as the second argument. Each binds all six raw file digests, hosted issues, project identity and board facts. A missing, extra, duplicate or stale acknowledgement stops resolution. The snapshot additionally binds policy, base, candidate, tree and private build. It records the planning revision separately so unrelated edits leave the fingerprint stable. No acknowledgement is stored or granted by this function.

## Enroll and check a private journal

Use two explicitly selected, distinct, owner-only directories in private application data outside Git on a local filesystem. Keep the enrollment independent of the journal directory. Supply absolute, canonical paths without symlinks. For tests use only newly allocated temporary directories for both. There is no home lookup or default location.

Construct `Journal(root, enrollment, project)` from `aitm_core.local_checks.journal` with the canonical project UUID. Call `create()` once for authorized first enrollment only. Retain both SQLite files, including on interruption. Missing files, incompatible storage, sidecars or a history mismatch require investigation. Never re-enroll to clear a hold. The independent history digest detects rollback of one file. Losing or restoring both together defeats this local protection. It assumes a trusted operator and machine.

Use a fresh resolved snapshot, canonical cycle UUID, approved check name and reviewed specification SHA-256 for `reserve(snapshot, cycle, check, spec_digest)`. Only a newly returned `Attempt` permits one launch. A pending claim is uncertain even if no output is visible. Investigate before choosing a new cycle. Submit the original attempt and a `Receipt` containing its challenge, boolean result and evidence SHA-256 to `finish` once. The caller must check the underlying execution evidence. The journal provides no execution or independent attestation.

A completed reservation returns a replay disposition. Preserve the original outcome, including failure. Use `verify` with the same arguments and freshly observed inputs for a read-only lookup. Neither operation grants credit. Keep Actual coverage partial and unavailable costs unknown. No journal entry updates GitHub, planning or workflow state.

## Run a private advisory check

Use the installed Python entry point with a verified selection and a newly resolved snapshot. Work in a clean disposable checkout of the reviewed commit. Even ignored files are refused. Review project configuration before preparing or executing it. Never use the operator’s checkout or an existing development environment.

For Core units, prepare a dedicated virtual environment outside Git using the reviewed absolute uv and Python executables, approved offline dependencies and the locked workspace. Set UV_PROJECT_ENVIRONMENT to that new location for preparation. Run uv sync with --locked --offline --all-packages and the selected Python. Keep dependency paths and executables private and stable. Do not include authentication material. Use the same checkout for preparation and verification.

From `aitm_core.local_checks.runner`, select `Tools(uv, environment)` for Core units or no tools for identity. Review the snapshot fingerprint, candidate and base, policy, checkout path, exact command and environment, executable and dependency bytes and outcome rule independently. Record the corresponding `specification(snapshot, check, selection, tools)` digest outside the checkout before execution. Never auto-approve a recomputed digest. The identity check compares the installed snapshot against this independent expectation in process. The unit check accepts only the literal test command, with the absolute pinned uv, a disposable HOME, offline mode and a fresh pytest report.

Pass `Process(selection, tools, reviewed_digest)` as the final argument of `run_check(snapshot, cycle, check, journal, process)`. Only identity and core-unit are available. A replay returns the recorded result without a new launch. Examine the receipt’s passed flag even on replay. A timeout or nonzero exit remains failed. Missing success evidence, conflicting inputs or changed tools hold the check. Never clear a pending claim to retry.

Keep the two private databases and the independent expectation. Validate the journal-matched receipt against that expectation, cycle and check. Receipts contain digests and measurements without raw output. They attest only to what this trusted machine recorded. A dishonest runner, same-user access, simultaneous loss of both databases or an input changed and restored between observations can defeat these controls. Environment isolation is not a hostile-code sandbox. This check does not establish current hosted state or authorize review, delivery, release or closure.

## Inspect, check and verify current evidence

Use the reviewed installation’s absolute launcher in the clean, disposable checkout. Pass an explicit absolute path to a private, owner-only JSON file outside Git. Keep the login home separate from the check environment. No profile, credential or journal is discovered automatically. Do not put tokens in the file.

| Profile entry | Value |
| --- | --- |
| `selection` | The approved Selection above, with nested Build, absolute paths encoded as strings and full commit and tree IDs. Keep the original planning base. |
| `cli`, `cli_digest`, `home`, `actor`, `item` | The approved Access values above, including numeric account and board item IDs. |
| `parent`, `target`, `dependent` | Each is a two-element array of issue number and immutable database ID. |
| `acknowledgements` | Optional absolute path to a separate owner-only JSON file outside Git. Its `differences` array contains only independently reviewed reason and fingerprint pairs. |
| `inspected` | Reviewed snapshot fingerprint from inspection. Required for check and verify. |
| `identity`, `core_unit` | Separately reviewed specification digest for each enabled check. Core units also require `tools` with absolute `uv` and `environment` paths. |
| `journal`, `enrollment` | Distinct private directories previously enrolled for this project. Required for check and verify. |

The example uses an existing story number. It does not authorize its execution. First inspect without acknowledgements. If review is required, stop and follow the discrepancy procedure above. After inspection, independently review the fingerprint and specification before adding them to the profile. Do not refresh pins automatically.

```sh
"$AITM" --json local inspect 1239 --profile "$PROFILE"
"$AITM" --json local check 1239 --profile "$PROFILE" --check identity --cycle "$CYCLE"
"$AITM" --json local verify 1239 --profile "$PROFILE" --check identity --cycle "$CYCLE"
```

Use a canonical UUID for the cycle. Use `core-unit` only with a separately qualified environment and reviewed specification. Each successful assessment obtains two matching fresh reads. A check, including replay, takes another pair after receiving the journal result. Verification never launches work. An unrelated planning descendant can qualify when the six records are unchanged and ancestry from both the approved base and execution revision is confirmed. Keep the original evidence if a later assessment holds. Older receipts without the execution revision cannot establish ancestry.

Only current successful verification exits zero. Failed checks exit 1, stale inputs or missing discrepancy review exit 2, and unavailable authority or evidence exits 5. Inspect is read-only and reports no execution verdict. A change restored between reads or made after the final observation can escape detection. Repeat verification at use. No command awards credit or changes workflow state.

## Check the #1446 adoption launcher offline

This one-run macOS arm64 check targets Core and GitHub from source
`d948ddf54473c4339650adbe1e22c1791306191a`. The reviewed wheel hashes,
CPython 3.13.9 executable hash and uv script body hash are in
[the qualification script](../../tools/qualification/adoption_launcher.py).
Use the retained wheels with those exact hashes. A rebuild or a matching
version label does not establish that identity.

Use a trusted checkout of the tool with the pinned planning history available.
Set `TRUSTED_PYTHON` to the absolute path of a trusted CPython 3.13.9,
`VENV` to the physical root of the selected private uv environment,
`WHEELS` to the physical directory containing the two reviewed wheels and
`EVIDENCE` to a fresh private directory outside the checkout. Keep the
installation and wheels quiescent. The OS, standard library and independently
qualified third-party dependencies are trusted. The verifier checks the two
application packages and their imports. It does not audit dependencies or
protect against a concurrent replacement.

Run from the repository root. The shell retains the first stdout receipt.
The sandbox denies networking and ordinary file writes, allowing Git to open
`/dev/null`. Use only a successful, nonempty receipt.

```sh
(
  set -euC
  umask 077
  check_adoption_launcher() {
    env -i HOME="$EVIDENCE" PATH=/usr/bin:/bin GIT_OPTIONAL_LOCKS=0 \
      GIT_ALLOW_PROTOCOL="" GIT_NO_LAZY_FETCH=1 /usr/bin/sandbox-exec \
      -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
      "$TRUSTED_PYTHON" -I -S -B -X pycache_prefix=/dev/null \
      tools/qualification/adoption_launcher.py "$VENV" "$WHEELS"
  }
  check_adoption_launcher > "$EVIDENCE/first.json"
  test -s "$EVIDENCE/first.json"
  check_adoption_launcher > "$EVIDENCE/repeat.json"
  cmp "$EVIDENCE/first.json" "$EVIDENCE/repeat.json"
)
```

The selected interpreter rechecks the installation before loading application
code. It calls the verified console entry point with no injected services for
one pinned migration dry run. On failure, retain stderr, inspect the reported
boundary and stop. A match grants no hosted authority, changes no user launcher
and cannot authorize a later invocation. Recheck before further work.
