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

## Generate an epic dependency map

After hydrating the plan, read back the children and prerequisites at the exact
planning commit. From the source checkout, use Python 3.13+, Git, Graphviz
`dot` on PATH and a complete local planning repository. The example uses the
second #133 qualification pin. Replace the repository path before running it.

```sh
(
set -e
repo=/path/to/planning-repo
pin=ea4a8384255e6ad8f28c69ffbd54f5399be0e78c
parent="$(mktemp -d "${TMPDIR:-/tmp}/aitm-dependencies.XXXXXX")"
python3.13 -m tools.story_dashboard.dependency_map \
  --repo "$repo" --commit "$pin" --epic 133 \
  --visibility-profile private-local-v1 --output "$parent/$pin"
printf 'Open %s\n' "$parent/$pin/dependency-map.md"
)
```

Choose an existing private parent outside the checkout and a new directory
name. The command stages and checks the files together, then publishes by
exclusive directory rename. An occupied destination or unsupported exclusive
rename fails closed. It reads local Git objects without fetching, uses the
commit's UTC committer timestamp as the lifecycle cutoff and leaves issues and
planning records unchanged. Each file records the full pin, cutoff, profile
key and SHA-256 digest.

- Open `dependency-map.md` in a Mermaid-capable reader for the overview and
  story list. Open `dependency-map.svg` for the Graphviz view. Arrows run
  from prerequisite to dependent. The dependent's `blocked-by` is authoritative.
- Read `dependency-audit.md` for omitted declarations, their shortest paths
  through displayed child arrows and discrepancies in reverse `blocking` fields.
  Boundary dependencies and explicit epic gates remain distinct. A nested
  boundary names the actual endpoint and its containing child when known.
- The map covers direct children. Cycle checks include admitted declarations
  touching a direct child or the selected epic. Chains elsewhere can go
  unchecked. Missing required records, invalid containment, unreadable required
  blockers or an incident cycle prevent generation.
- An incomplete scan can mark **all** outgoing coverage partial, even when no
  links are known. Uncertain nested ancestry leaves the affected direction
  partial without guessing the containing child. Unresolved allowed endpoints
  remain visible. Restricted coverage describes only the admitted scope.
  Unknown state and incomplete coverage provide no assurance of readiness.
  Use the normal pickup checks.

### Review and attachment

Keep `private-local-v1` output local. It cannot be attached. This CLI has no
trusted owner approval registry and rejects attachment requests. A pinned
profile file or `--attachment-destination` alone cannot grant approval.

When the owning project supplies an independent binding for the repository,
pin, approval reference and exact profile digest, regenerate for the approved
audience and matching destination. Confirm source pin access and review the
exact Markdown, SVG including metadata, links, audit and diagnostics against
that scope. Record the pin, UTC cutoff, versioned profile, digest and
authorized destination. In a separate planning commit place only the approved
bundle under the epic's
`plan/dependency-maps/<source-planning-commit>/<visibility-profile>/` and link
`dependency-map.md` from the plan or story. Retain earlier evidence. Generate
and review a fresh pin after membership, prerequisite or gate changes.
State-only refreshes are on demand.

### Replay the #133 qualification

The static replay passed with the local `github.com/kburson/aitm` planning
objects and Graphviz 15.1.1. Both pins reproduced the receipt's 41 children
and 64 internal declarations, 55 displayed internal arrows, nine audited paths
and the separate #133 → #2 gate. Neither included #160 → #162. Story #142
changed from Plan at `05d33307c0164557359cb605e78158fc73d177d5` to Develop
at `ea4a8384255e6ad8f28c69ffbd54f5399be0e78c` with the same edges and paths.
The test checks both renderings and preserves the first bundle byte for byte
while generating the second. Compare SVG graph content across renderer and
font versions.

```sh
python3.13 -m unittest discover -s tools/story_dashboard/tests -p 'test_*.py'
AITM_DEPENDENCY_REPLAY_REPO=/path/to/planning-repo \
  python3.13 -m unittest discover -s tools/story_dashboard/tests \
  -p 'test_dependency_map_replay.py' -v
```

The default suite skips the replay when the variable is unset. Only the
explicit replay qualifies the historical result. A requested replay fails
if Git, either commit or Graphviz is unavailable.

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
They show the issue number as text with a null JSON URL by default.
For private link qualification only, pass the approved M2 fixture reference
with `--synthetic-issue "$ref"`. Set `ref` to the output of
`python -IB tools/qualification/preview_issue.py` using the pinned
private GitHub provider installation. Only namespace 321 and the
canonical GitHub issue URL for the pilot ID in `synthetic-scope/map-fixture`
are accepted. Never infer
approval from a story field. Verify the destination without following it.
The option is rejected for local-review. The two approved pilot pins keep
their existing local issue destination.

Linked and unlinked synthetic runs use separate channels. Earlier synthetic
outputs remain on disk in their original channel. Regenerate previews and
use the path printed by the new build.

Each channel directory binds visibility, repository, project, reader, report
and rate basis. Historical replays cannot move a current-reader pointer.
The publisher locks the channel and verifies the previous bundle before
advancing `current.json`. Exact replays are safe. A different publication
at the same commit requires a later cutoff. New commits must descend from
the previous pin and retain or advance its cutoff. Use a fresh external
output root to start a separate replay or change fixed inputs. Preserve
earlier directories for readback if an interrupted run leaves an unreferenced
bundle.

## Pinned Pages release

The coverage workflow archives coverage alone. After successful trunk CI, its
read-only build stages a fixed Viewer under `/aitm/viewer/` for the combined
Pages artifact. The deploy job still checks current trunk. PRs exercise the
synthetic fixture without access to the Pages environment.

The operator sets the existing `github-pages` environment secret
`AITM_VIEWER_RELEASE_1382` to an authorized selection. Use the exact approved
HTML and snapshot, each standard base64, joined by a dot without whitespace
(8192 bytes maximum). The two manifest pins identify historical releases.
A pin alone does not grant permission. Keep payloads out of Git, inputs and
logs. Only the staging step and final selection check map the value. The
browser warns after 24 hours from the fixed cutoff.

### Manual refresh and withdrawal

The manual workflow binds both staging and deployment directly to the
trunk-only github-pages environment. An empty selection stops staging.
Check the failed step and reason before counting a rejected generation
as a successful negative test. Both publishers share the deployment queue.

1. Confirm the approved audience, source eligibility, exact bytes and current
   trunk. Use one operator. Wait for all prior deploys to finish and reconcile
   uncertain results before changing the selection.
2. Use **Refresh pinned Viewer** on trunk with the successful automatic
   coverage run ID for that commit and the lowercase SHA-256 of the exact
   environment value without a newline. The build verifies the producer,
   restores its coverage-only archive and checks the selection and file pins.
   Deployment rechecks trunk and the fresh selection under the Pages queue.
3. For a cancellation drill, enable the two-minute hold and cancel before
   upload. Only for an authorized supersession drill, change the selection
   during that hold and require the downstream deployment check to fail.
   Never rotate during deployment. A stale dispatch must fail. Verify the last
   good release independently before retrying, and only while still eligible.
4. For withdrawal set the literal `withdraw` and dispatch with its hash.
   Verify the coverage-only artifact, public coverage and absent Viewer paths.
   Remove identified ineligible Pages artifacts after retaining private evidence.
   Never restore withdrawn data. The literal `synthetic` selects the separately
   pinned synthetic control when authorized. Neither control accepts a payload.
5. Confirm deployment identity and archive bytes, both Viewer entry points,
   manifests, snapshot, old paths, conditional requests and cache behavior.
   Confirm coverage against the source archive. Cached and saved copies may
   persist after withdrawal. Stop on drift and withdraw if eligibility is lost.
   These manual controls require a single operator and do not revoke public copies.

### Synthetic control

The sample link may lead to a missing page.

For a local rehearsal use a fresh directory outside any Git worktree.

```sh
site=$(mktemp -d)
python3.13 -m tools.story_dashboard.synthetic_pages "$site"
shasum -a 256 "$site/viewer/manifest.json"
```

The manifest digest names the release directory. Verify both listed files
there, then compare its HTML and manifest with the two files at the Viewer
root. Check that the coverage root still serves the combined build.

The synthetic fixture and template are rollback inputs. Changes require
separate review and a new approved rollback pin.

### Synthetic dependency map rehearsal

Use `tools.story_dashboard.synthetic_map.render` only with the verified local
installation and its synthetic four-row restricted fixture. The caller verifies
the source revision, authority and installed wheels privately. Pass the decoded
Core snapshot and a mapping of installed asset names to bytes. The result is a
fresh in-memory file set for isolated browser checks. No workflow publishes it.

The public example has its own release cutoff, fixed independently of native
edits. Its SHA-256 covers the canonical map JSON. The trusted page checks this
digest before rendering. This detects mixed files but does not authenticate a
replacement page. Keep a separate inventory digest for the entire file set.
The age warning uses the browser clock and starts strictly after 24 hours.
Restricted coverage applies to every row, including empty dependency lists.
Static files cannot revoke previously delivered copies. Real records, hosted
qualification and deployment each need separate approval.

### Temporary synthetic Pages qualification

Only the manual **Refresh pinned Viewer** workflow accepts an optional
`map_generation`. Omitting it leaves maps out of the fresh Pages archive.
The automatic publisher also omits maps. Only the approved B manifest can
accompany this exact synthetic fixture at `viewer/maps/`.

1. With explicit authorization, reproduce the reviewed files from the installed
   Viewer. Match the full inventory pin in `hosted_map.py`. Stop on drift or an
   existing rehearsal value. Use a single operator and reconcile pending jobs.
2. In the trunk-only github-pages environment set `AITM_MAP_REHEARSAL_1241`
   via stdin to a fresh 32-character lowercase random hex nonce, a dot and the
   canonical base64 of the concatenated files in LENGTHS order. No newline.
   Never supply a real graph. Pass only the SHA-256 of that value as
   `map_generation`, alongside the regular generation and coverage run.
3. Verify the Pages archive, deployment and anonymous browser readback.
   The deploy job independently checks both generations. To end the rehearsal
   remove the temporary value and dispatch the regular B refresh without maps.
   Verify the old paths return 404. Removal alone does not withdraw a live site.
   Never reuse a generation. Previously cached or saved copies can survive.

## Offline restricted candidate

`map_candidate.render` accepts three verified v0 headers in ascending order
(an epic and two children, with the second depending on the first).
The private operator must independently establish source revision, public
visibility, issuer, canonical links, scope, cutoff and approved data digest.
Never derive approval from the supplied records or expose this as a request
handler. Keep inputs, output and inventory outside Git. Verify every file
against the reviewed inventory before use. The synthetic hosting validator
remains restricted to its fixture. This module grants no publication authority.

## Manual graph staging and withdrawal

Only a trusted operator with separate owner approval for the exact public
site may set the temporary github-pages environment selection
`AITM_GRAPH_STAGE_1241`. Upload itself discloses content. Treat downloads
and caches as permanent. An environment administrator is trusted, and the
workflow cannot establish owner consent or live issue visibility. Recheck
both, source bindings, archive and audience before staging and deployment.
Keep all payloads and approval records outside Git and logs.

Use the current successful automatic coverage run and Viewer B. Join these
ASCII fields with literal dots, without a terminal newline.

1. Fresh 128-bit random nonce as lowercase hex
2. Expiry in UTC epoch seconds
3. Current trunk commit SHA
4. Automatic coverage run ID
5. Approved canonical data SHA-256
6. Approved site inventory SHA-256 using `graph_release.inventory_pin` over
   every relative POSIX filename mapped to its lowercase SHA-256
7. Standard padded base64 of the eight installed assets in ascending
   filename order at fixed lengths, followed by canonical packet bytes

Set only `release_generation` for this graph, the lowercase SHA-256 of the
whole selection. Keep legacy `map_generation` empty. A fresh deployment job
checks the selection again. Use the post-upload hold only with synthetic
data. Secrets are job snapshots. Revocation cannot cancel an already
authorized deployment atomically.

For recovery stop concurrent writers, remove the owned selection, reconcile
pending jobs and dispatch with both graph inputs blank. Restore B only while
eligible, otherwise follow the coverage-only withdrawal procedure. Inspect
the complete archive, deployment and direct anonymous routes, retire affected
artifacts and verify absence. Never reuse an old generation.
