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

- **Actual** in the dashboard is delivery time from pickup through Done. Backlog, Ready for Planning, and pauses solely for user input are deducted once. Local tools, CI and independent review remain in the delivery window. An epic adds distinct child delivery times and evidenced direct orchestration. Calendar elapsed is displayed separately.
- The versioned snapshot field `delivery.actual` is the source for new board projections. The `timing.actual` field in the original snapshot contract retains engaged effort for historical consumers. `delivery` includes evidence links, parking intervals, user-pause deductions, reviewer wall time, and pickup and Done timestamps.
- **Observed working wall time** counts overlapping work once. Workflow elapsed and age use their own all-phase and implementation boundaries. Check the scope shown on each measure.
- **Owner wait** and **Cost** each have their own coverage and evidence. Owner wait needs evidenced boundaries. Cost uses separately verified provider usage at the chosen report cutoff. Supply a validated local selector with `--usage-report selector.json` on the snapshot command if available. Unknown Cost has no implied zero price.
- **Partial** marks observed evidence with incomplete coverage. Expand the measure to see its evidence-through, basis and sources. For calibration, compare estimates to complete Actual evidence for the same phase and agent scope.

Use the same planning pin, cutoff and optional usage selector to reproduce a view. To refresh, fetch planning, set a new pin and UTC cutoff, choose a separate output directory, and rerun both commands. Keep a prior snapshot and validation pair when you want to compare them later.

Use the [capture and board readback guide](operator.md) to record new evidence and verify a manual board update.

## Reproduce the qualification

Use the commands above with these exact planning inputs. Choose a fresh output directory for each view.

| View | Planning commit | UTC cutoff |
| --- | --- | --- |
| Historical backfill | `17761cc1928fd916cf32a9c078d4a742bfcb32b8` | `2026-11-11T04:23:16Z` |
| Live capture pilot | `527dce9bd7847181a67dc23c6bb2c9844f15c87f` | `2026-11-11T04:45:27Z` |

The historical view includes #111's 2.5 h estimate, 36m 26.725s of partial Actual, and 12m 54s of implementation elapsed. All-phase elapsed and Cost are Unknown for #111. The later view shows #191's separate partial pilot Actual and its Unknown owner wait. Filter by epic #100 or #181 to inspect the corresponding story and epic evidence.

[Qualification evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/001/193/plan/delivery-checklist.md) retains the pinned digests and offline readback.

## Story clock

Open **Timing and evidence** to see the **Story clock** for a story with assignment receipts. Clock time includes the intervals during which an agent was assigned, including blocked time. First start to last release includes time between assignments. Verified delivery elapsed has its own endpoint. Engaged wall time counts parallel work once, and engaged agent-hours add each agent's effort. Idle covers intervals when every occupying agent had an evidenced wait. Unclassified time accounts for coverage gaps within measured windows. Expand the assignment and wait timeline to read the observed pickup, resume, and release boundaries and the waits that overlapped another agent's work.

New `estimate --hours` records use delivery hours by default. Use `--basis clock` for gross assignment-clock estimates or `--basis effort` for engagement estimates. In a manual planning story record, use `estimate: {"hours": 4}` for a clock estimate. Historical `agent_hours` and `agent-hours` keep their effort basis. The dashboard shows under or over estimate when the estimate and complete actual evidence share a basis and scope. The clock cost view prefers a complete independently verified bill and identifies estimates as such. Timing and cost coverage are shown independently. See the [receipt guide](capture.md) for capture and source evidence.
