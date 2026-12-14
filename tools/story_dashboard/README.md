# Local story dashboard

Read a pinned AITM planning commit and generate a standalone HTML dashboard. It runs offline in a browser. Refresh by rebuilding from a new planning pin and explicit UTC cutoff.

## Build and open

On macOS, run this from the root of your `trunk` checkout:

```sh
make dashboard
```

This fetches the latest `origin/planning`, builds a fresh snapshot in a
private temporary directory, prints the HTML path, and opens it in your browser.
It uses Git, Make, and Python 3.13 or later. To use another Python executable,
set `PYTHON_BIN`, for example `make dashboard PYTHON_BIN=python3.14`.

### Build manually or reproduce a pinned snapshot

Use a POSIX system, Python 3.13 or later, Git, and a complete clone of AITM with the dashboard tools on trunk. Run these commands from the source checkout. They use `python3.13` by default. Set `PYTHON_BIN` to another Python 3.13+ executable if needed. The qualification used macOS, Python 3.13.9 and Chrome. A shallow clone can omit historical planning pins. Keep output in a private directory outside every Git worktree. The UTC cutoff must be at or after the selected planning commit and the receipt registrations you intend to include.

```sh
(
set -e
python_bin="${PYTHON_BIN:-python3.13}"
"$python_bin" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 13) else "Python 3.13 or later is required")'
git fetch origin refs/heads/planning:refs/remotes/origin/planning
reader="$(pwd -P)"
planning_sha="$(git rev-parse origin/planning)"
cutoff_utc="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
output="$(mktemp -d "${TMPDIR:-/tmp}/aitm-story-dashboard.XXXXXX")"

"$python_bin" -m tools.story_dashboard.snapshot \
  --repo "$reader" --commit "$planning_sha" --as-of "$cutoff_utc" \
  --output "$output"
"$python_bin" -m tools.story_dashboard.render \
  --snapshot "$output/snapshot.json" --output "$output/dashboard.html"

shasum -a 256 "$output/snapshot.json"
printf 'Open %s\n' "$output/dashboard.html"
)
```

Match the digest to `snapshot_sha256` in `validation.json`. The report records source and coverage gaps. Open `dashboard.html` directly from disk. Use the epic, state and Actual coverage filters, then expand **Timing and evidence** on an epic or child. A link opens the corresponding GitHub issue or commit-pinned source when selected.

## Read the numbers

- **Actual** is verified delivery time. Tool, CI and review waits remain in elapsed delivery. Backlog, Ready for Planning and user-only pauses are excluded. The versioned delivery contract describes epic aggregation and evidence admission. [M6 delivery timing contract](delivery-contract.md)
- **Observed working wall time** counts overlapping work once. Workflow elapsed and age use their own all-phase and implementation boundaries. Check the scope shown on each measure.
- **Owner wait** and **Cost** each have their own coverage and evidence. Owner wait needs evidenced boundaries. Cost uses separately verified provider usage at the chosen report cutoff. Supply a validated local selector with `--usage-report selector.json` on the snapshot command if available. Unknown Cost has no implied zero price.
- **Partial** and **Unknown** leave Delivery Actual blank. Expand timing details to review legacy effort, the coverage reason and any separate elapsed or cost evidence.

Use the same planning pin, cutoff and optional usage selector to reproduce a view. To refresh, fetch planning, set a new pin and UTC cutoff, choose a separate output directory, and rerun both commands. Keep a prior snapshot and validation pair when you want to compare them later.

Use the [capture and board readback guide](operator.md) to record new evidence and verify a manual board update.

## Reproduce the qualification

Use the commands above with these exact planning inputs. Choose a fresh output directory for each view.

| View | Planning commit | UTC cutoff |
| --- | --- | --- |
| Historical backfill | `17761cc1928fd916cf32a9c078d4a742bfcb32b8` | `2026-11-11T04:23:16Z` |
| Live capture pilot | `527dce9bd7847181a67dc23c6bb2c9844f15c87f` | `2026-11-11T04:45:27Z` |

The historical view includes #111's 2.5 h estimate, 36m 26.725s of partial legacy effort, and 12m 54s of implementation elapsed. All-phase elapsed and Cost are Unknown for #111. The later view shows #191's separate partial pilot effort and its Unknown owner wait. Filter by epic #100 or #181 to inspect the corresponding story and epic evidence.

[Qualification evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/001/193/plan/delivery-checklist.md) retains the pinned digests and offline readback.

## Story clock

Open **Timing and evidence** to see the **Story clock** for a story with assignment receipts. Clock time includes the intervals during which an agent was assigned, including blocked time. First start to last release includes time between assignments. Verified delivery elapsed has its own endpoint. Engaged wall time counts parallel work once, and engaged agent-hours add each agent's effort. Idle covers intervals when every occupying agent had an evidenced wait. Unclassified time accounts for coverage gaps within measured windows. Expand the assignment and wait timeline to read the observed pickup, resume, and release boundaries and the waits that overlapped another agent's work.

New `estimate --hours` records use clock hours by default. Use `--basis effort` for a new effort estimate. In a manual planning story record, use `estimate: {"hours": 4}` for a clock estimate. Historical `agent_hours` and `agent-hours` keep their effort basis. The dashboard shows under or over estimate when the estimate and complete actual evidence share a basis and scope. The clock cost view prefers a complete independently verified bill and identifies estimates as such. Timing and cost coverage are shown independently. See the [receipt guide](capture.md) for capture and source evidence.

## Private M6 offline preview

Use this separate preview only for private local review and CI qualification.
Keep the output local. No hosting, uploads, shared links or scheduled refresh
are approved. The ordinary `make dashboard` path is unchanged.

Run from a clean source checkout with Python 3.13+, POSIX directory locking
and full Git history. The complete clone must contain the pinned dashboard
reader commits and the planning history. The command reads local Git objects
without fetching. Set `planning` to another complete planning clone if needed.

```sh
planning="$PWD"
out="$(mktemp -d)"
builder="$(git rev-parse HEAD)"
before=5aa53d3c9a1dfb2c49a91cac45aadb37a1d5088d
after=374ca84f9707e95e30a81f6bb5a24ad226dfdcd5
record=622c47c78f28ae93aa7a0f166d4702de1787ef38

build_preview() {
  python3.13 -m tools.story_dashboard.preview \
    --planning-repo "$planning" --builder-sha "$builder" \
    --as-of 2026-11-12T00:17:40Z --built-at 2026-11-13T00:00:00Z \
    --freshness-hours 24 --output "$out" "$@"
}
build_preview --visibility synthetic --planning-sha "$before"
build_preview --visibility local-review --reader historical --planning-sha "$before"
page="$(build_preview --visibility local-review --reader historical \
  --planning-sha "$after" --verification-pin "$record")"
printf '%s\n' "$page"
```

Open the printed `index.html` directly, even when offline. The historical
example deliberately uses a fixed build time so it will show a stale warning.
Use Tab and Enter to inspect each evidence section. Check that the browser's
planning commit equals the exact requested commit and the manifest's
`planning_sha`. File hashes are separate. Verify the directory identity,
both files and the selected pointer using the same shell variables.

```sh
python3.13 - "$page" "$after" <<'PY'
import hashlib, json, sys
from pathlib import Path

directory = Path(sys.argv[1]).parent
manifest = (directory / "manifest.json").read_bytes()
assert hashlib.sha256(manifest).hexdigest() == directory.name
assert json.loads((directory.parent / "current.json").read_bytes())["bundle"] == directory.name
report = json.loads(manifest)
assert report["planning_sha"] == sys.argv[2]
assert set(report["files"]) == {"index.html", "preview.json"}
for name, digest in report["files"].items():
    assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest
print("Verified", report["planning_sha"])
PY
```

The two approved historical pins show only #139. The earlier pin has no work
receipt. The later pin counts the turn and nested tool once for 1,208 ms.
Only Actual and working wall have retained verification, both at
`2026-11-12T00:17:47.654Z`. Wait and Cost stay unknown. For a separate
comparison use `--reader current` without `--verification-pin`. This selects
the reviewed source baseline recorded in the preview, with its own hashes.
Synthetic controls use generated data and cannot accept a verification pin.

Each channel directory binds visibility, repository, project, reader, report
and rate basis. Historical replays cannot move a current-reader pointer.
The publisher locks the channel and verifies the previous bundle before
advancing `current.json`. Exact replays are safe. A different publication
at the same commit requires a later cutoff. New commits must descend from
the previous pin and retain or advance its cutoff. Use a fresh external
output root to start a separate replay or change fixed inputs. Preserve
earlier directories for readback if an interrupted run leaves an unreferenced
bundle.
