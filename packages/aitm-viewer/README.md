# Private M6 viewer

Use a private Core 0.1.0 wheel from #72 and its matching requirements export.
The [Core build procedure](../../docs/release/core-m1.md) applies at
`ad86ece8ca4d7158a35603cf4da48c64007eaecb`. From the viewer source checkout
set PRIVATE to the absolute path of the local directory containing those two
files. Use uv 0.10.6, Python 3.13.9 and Node 24 for the build.

```sh
set -e
build=$(mktemp -d)
(cd "$PRIVATE" && shasum -a 256 -c <<'CHECK'
83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df  aitm_core-0.1.0-py3-none-any.whl
0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd  requirements.txt
CHECK
)
uv venv --python 3.13.9 "$build/venv"
py="$build/venv/bin/python"
uv pip install --python "$py" --require-hashes -r "$PRIVATE/requirements.txt"
uv pip install --python "$py" --no-deps "$PRIVATE/aitm_core-0.1.0-py3-none-any.whl"
(
  cd packages/aitm-viewer/web
  npm ci --ignore-scripts --no-audit --no-fund
  "$py" generate.py > "$build/generated.ts"
  cmp src/core.generated.ts "$build/generated.ts"
  npm run build
  npm test
)
uv build --offline --wheel --no-sources --out-dir "$build" packages/aitm-viewer
uv pip install --python "$py" --no-deps "$build"/aitm_viewer-*.whl
uv pip check --python "$py"
"$py" -m aitm_viewer --demo --open
```

## Read a local repository

The demo contains fictional stories. Use a Core installation and an explicit
display list to read a repository. Replace the example IDs and labels with
approved values. Use an existing trusted anchor and installation file.

```sh
"$py" -m aitm_viewer --repository "$repo" --anchor "$anchor" \
  --installation "$installation" --approve '1=Project' --approve '2=Overview'
```

Core also discovers the viewer through the aitm.extensions entry point.
Use `aitm viewer` with the same options where policy explicitly enables viewer.
Node is unnecessary at runtime. Open the printed loopback URL locally and
keep it private. Ctrl-C stops the server. Restart for a new snapshot and URL.
Keep port forwarding off. Discuss offers text to copy and runs nothing.

An unavailable view means the inputs could not be verified. Check the
installation, local planning history and approvals. Only approved story
labels and scoped relationships are shown. Real documents, timing and Cost
without approved data are unavailable. The [offline pilot](../../tools/story_dashboard/README.md)
uses independent pinned data. Its metrics are checked for compatibility
without merging historical observations into a live tree.

## Verify privately

The Private viewer workflow builds both wheels on the runner, runs the
Python and browser tests and checks a synthetic offline bundle. For a local
browser check set CHROME_PATH to a Chrome executable and run
`VIEWER_PYTHON="$py" node packages/aitm-viewer/web/smoke.mjs` with optional
pilot index.html paths. Keep wheels and snapshots local. Hosting, live board
parity and any eventual public release are deferred under #1171.

## Private metrics v2

Open **#107 Map channel depths** in the synthetic demo. It shows a two-hour
delivery with one agent-hour followed by one hour of unattended CI. Average
concurrency is 0.5. Tab to a timeline interval and press Enter for UTC endpoints
and exact milliseconds. The scope selector filters measurement rows while
the summary and common time axis stay inclusive. The fictional projection in
`demo_timeline()` and sequential, staged and parallel cases in
`web/tests/metrics.mjs` are offline parity fixtures for #257 and #259.
The preview does not qualify live capture or publication.

For a real export, use a private Core build with the v2 codec. Keep the
original pinned wheel for the legacy check above. Add
`--metrics-pin /private/run.pin` to the local repository command. The
selected story must also be approved. Place the immutable Core report envelope
at `/private/run.json` and canonical manifest at `/private/run.manifest.json`.
Only use an independently trusted current authority file for a sealed export.
Never create the authority by copying pins from untrusted input. The operator
is responsible for selecting the current revision, including after repricing.
The viewer has no live revision lookup.

The authority is a JSON object with these fields.

| Fields | Authority |
| --- | --- |
| `commit`, `planning_tree` | Exact planning snapshot commit and Git tree |
| `project`, `root`, `story`, `tree` | Metrics project, numeric root and story, membership digest |
| `version`, `digest`, `manifest`, `cutoff_ms` | `aitm.metrics/v2`, report digest, manifest digest and integer report cutoff |
| Optional `grants` | Array of approved public-facing pseudonymous grant IDs. Other IDs receive local aliases |
| Optional `estimate_basis` | `agent_hours`, `delivery_hours` or `unknown` (default) |

The snapshot fails closed on mismatched pins or absent requested inputs.
Without the option, the viewer needs no v2 imports. Actor aliases are local
to the selected report. Unrecognized reasons display as other gaps. The
timeline shows only evidenced intervals from the manifest. Attribution totals
without interval evidence do not create synthetic actor spans.
