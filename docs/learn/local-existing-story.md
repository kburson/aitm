# Check the existing #1239 story locally

Use this private macOS rehearsal to answer two questions. Does installed Core
resolve the original issue and its relationships? Do Core units pass on that
same clean trunk revision? Neither result qualifies export behavior, D2 or
Viewer compatibility. Leave #1239 open and #1240 blocked. Never initialize,
bind, publish, sync, repair or advance a lifecycle here.

## Prepare a single-use session

The custodian and an independent reviewer supply a private directory (KIT)
and the SHA-256 of its checksums file separately. Stop if either is absent.
Use one trusted operator, a quiet window and an approved existing GitHub CLI
login. The reader makes fixed GETs only. The account may have broader rights.
Never supply tokens, enable tracing or save response bodies.

For the custodian, prepare outside Git with umask 077 and absolute physical
paths. Keep the build and all evidence private.

1. From reviewed clean trunk run
   `uv run --locked --python 3.13 python tools/qualification/self_adoption.py`.
   Keep the resulting private build intact. Compare manifest revision, tree,
   six wheel hashes, requirements, Python and sibling aitm against independent
   build records. Leave the normal launcher alone.
2. Use a new clean detached worktree at the same revision, with local trunk
   and planning matching hosted heads. Preserve old history. Prepare a dedicated
   external environment via `UV_PROJECT_ENVIRONMENT="$KIT/env" uv sync --offline --locked --all-packages --python "$PYTHON" --link-mode copy`
   there with reviewed Python 3.13. Create empty separate data and enrollment
   directories under KIT. Use mode 700 for private directories, 600 for JSON.
3. Prepare inspect.json with a selection (root, build, project UUID as project,
   repository_id, trunk, planning, candidate, tree). Build holds manifest path,
   manifest_digest, python_digest and launcher_digest. Add top-level cli (gh),
   cli_digest, home, actor ID, item ID and parent, target and dependent pairs
   of issue number and database ID. Pin against independent authority records
   for kburson/aitm, Project 24 and #1 → #1239 → #1240.
4. Inspect without acknowledgements as below. Compare the initial null-story
   draft to #1's graduation path and URL. Compare the exact historical #1239
   body before rank synchronization to the hosted body and verify unchanged
   acceptance and current planning and board rank. Obtain separate explicit
   decisions for this rehearsal on each exact reason and fingerprint. Only
   after approval create ack.json with `{"differences":[{"reason":"…","fingerprint":"…"}]}`
   containing both decisions. Never auto-accept observed differences.
5. Add acknowledgements (absolute ack.json path) to a copy, inspect again
   and independently check the resulting fingerprint and graph. Supply
   run.json with those fields plus inspected (fingerprint), identity and
   core_unit (reviewed specification digests), tools (uv and environment
   paths), journal (data path) and enrollment. Verify the specifications
   against the reviewed snapshot using installed
   `aitm_core.local_checks.runner.specification(snapshot, name, selection, tools)`.
   Review the locked offline command, uv digest and environment inventory
   independently. Use a fresh UUID in cycle. Sign off the input list by
   supplying a SHA-256 checksums file covering both profiles, ack.json, cycle,
   manifest, requirements, wheels, Python, launcher, gh, uv and policy.
   Distribute its digest separately. Do not enroll yet.

## Fresh operator

Use bash with jq, Git and shasum. Set KIT and EXPECTED to the supplied
directory and checksums digest. Run each section in order. Stop on any
unexpected result. Keep the shell open or restore variables from the same
verified inputs. Each CLI call starts a new process.

```bash
set -eu
umask 077
cd "${KIT:?}"
test "$(shasum -a 256 checksums | cut -d' ' -f1)" = "${EXPECTED:?}"
shasum -a 256 -c checksums > validated
get() { jq -er "$1" "$KIT/run.json"; }
src=$(get .selection.root)
manifest=$(get .selection.build.manifest)
bin=$(dirname "$manifest")/venv/bin
cycle=$(cat cycle)
test "$(jq -r .revision "$manifest")" = "$(get .selection.trunk)"
test "$(jq -r .tree "$manifest")" = "$(get .selection.tree)"
test "$(jq '.wheels|length' "$manifest")" = 6
jq '.differences' ack.json
cd "$src"
test "$(git rev-parse HEAD)" = "$(get .selection.trunk)"
test "$(git rev-parse HEAD^{tree})" = "$(get .selection.tree)"
test "$(git rev-parse trunk)" = "$(get .selection.trunk)"
test "$(git rev-parse planning)" = "$(get .selection.planning)"
status=$(git status --porcelain --ignored)
test -z "$status"
git show-ref > "$KIT/refs.before"
private() { env -i HOME="$HOME" PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$@"; }
local_cli() { private "$bin/aitm" --json local "$1" 1239 --profile "$KIT/$2.json" "${@:3}"; }
rc=0
local_cli inspect inspect > "$KIT/hold" || rc=$?
test "$rc" = 2
jq .evidence "$KIT/hold"
local_cli inspect run > "$KIT/accepted"
jq .evidence "$KIT/accepted"
```

Require review-required for exactly the two approved pairs, then inspected
with the same pairs, selected build, revisions, tree, #1 parent, #1240
dependent, accepted scope and run.json fingerprint. Check every value.
For this rehearsal the target acceptance SHA-256 is
`2ef49aa60fa5708aa838880e4ae9913d3602cf8f775a6e2072d2ba822c750dc5`.
The installed inspection rereads hosted facts and compares all six planning
records and the target board fields. A changed value requires new review.

## Execute once and restart

Only for a confirmed first enrollment, with both directories empty, run
this block once. Never recreate either store on retry.

```bash
private "$bin/python" -I -B - "$KIT/run.json" <<'PY'
import json, sys
from pathlib import Path
from aitm_core.local_checks.journal import Journal
p = json.load(open(sys.argv[1]))
a, b = Path(p["journal"]), Path(p["enrollment"])
assert not any(a.iterdir()) and not any(b.iterdir())
Journal(a, b, p["selection"]["project"]).create()
PY
for name in identity core-unit; do
  local_cli check run --check "$name" --cycle "$cycle" > "$KIT/$name.first"
  jq .evidence "$KIT/$name.first"
done
```

Require advisory current twice without replay. Core runs only
`uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit`.
For the restart use the same profiles, stores and cycle. Never pick another
cycle to clear a hold.

```bash
stores() { shasum -a 256 "$KIT"/{data,enrollment}/*; }
stores > "$KIT/saved"
for name in identity core-unit; do
  local_cli verify run --check "$name" --cycle "$cycle" > "$KIT/$name.verify"
  local_cli check run --check "$name" --cycle "$cycle" > "$KIT/$name.retry"
  jq '{operation_id,evidence}' "$KIT/$name."{first,verify,retry}
done
stores > "$KIT/reopened"
cmp "$KIT/saved" "$KIT/reopened"
git show-ref > "$KIT/refs.after"
cmp "$KIT/refs.before" "$KIT/refs.after"
status=$(git status --porcelain --ignored)
test -z "$status"
cd "$KIT"
shasum -a 256 -c checksums > revalidated
private "$bin/python" -I -B - <<'PY'
import json, sqlite3
db = sqlite3.connect("file:data/journal.sqlite3?mode=ro", uri=True)
assert db.execute("select count(*) from claims").fetchone() == (2,)
rows = [json.loads(r) for r, in db.execute("select receipt from results")]
assert len(rows) == 2 and all(r["passed"] for r in rows)
print(sorted(r["execution"]["passes"] for r in rows))
db.close()
PY
```

Require fresh operation IDs, current verification and the original receipt
digest for each check throughout. Only retries must say replay. Expect zero
pytest cases for identity and a positive passing count for units. Report
counts and decisions privately. The custodian compares independent hosted
reads, history, planning hashes and refs before and after the session.

## Exit or hold

On stale or review-required (2), stop and review changes. On unavailable
(5), check login, pins and the original pair of stores. Preserve incomplete
claims for investigation. On failed tests retain the result and diagnose
before a separately reviewed cycle. Never edit a receipt or repeat a launch
to manufacture success. Test substitutions and closure only on disposable
copies with fake hosted reads.

On every exit close the shell and return the kit to the custodian to retire
the profiles, retain private evidence and resume the existing procedure.
Leave the existing login, refs and launcher alone. Unexpected remote effects
require immediate investigation before any rerun. No live rollback is expected.
