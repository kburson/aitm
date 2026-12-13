# Core M1 release workflow

Core M1 uses a privately installed wheel. Public distribution is deferred. The [qualification record](core-m1-evidence.json) identifies the tested source and bytes. It does not authorize publication, production adoption or cutover.

## Reproduce the private installation

Use a clean checkout of the commit recorded in `source`, Python 3.13.9 and a populated uv cache matching the project lock. Run from the repository root. The commands build outside the checkout and stop on any digest mismatch.

```sh
set -eu
dest=$(mktemp -d)
test "$(git rev-parse HEAD)" = ad86ece8ca4d7158a35603cf4da48c64007eaecb
test -z "$(git status --porcelain)"
uv build --offline --wheel --no-sources --out-dir "$dest" packages/aitm-core
wheel="$dest/aitm_core-0.1.0-py3-none-any.whl"
printf '%s  %s\n' 83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df "$wheel" | shasum -a 256 -c -
uv export --offline --locked --package aitm-core --no-emit-workspace --no-header --no-annotate --output-file "$dest/requirements.txt" >/dev/null
printf '%s  %s\n' 0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd "$dest/requirements.txt" | shasum -a 256 -c -
uv venv --offline --python 3.13.9 "$dest/venv"
uv pip install --offline --python "$dest/venv/bin/python" -c "$dest/requirements.txt" "$wheel"
uv pip check --offline --python "$dest/venv/bin/python"
(cd "$dest" && ./venv/bin/aitm --help)
```

Use the installed runner for qualification. The smoke check above only demonstrates installation. The one-time sync benchmark writes to a disposable local Git remote. No distribution assets are uploaded by these steps.

## Deferred public distribution

The following procedure is reserved for a separately authorized future release. The Core release workflow prepares a versioned wheel and hash-locked qualification recipe. GitHub Releases is the planned distribution surface. #70 delivered the workflow and candidate handoff.

## Prepare and qualify the candidate

A same-repository pull request runs **Core release candidate** against GitHub's synthetic merge commit. After the release source lands on trunk, independently qualify the exact source. In **Core release** on `trunk`, supply the Core package version and full source commit with `publish` off. The workflow admits only a commit reachable from its trunk controller and runs C59 in an archive of the admitted source.

Download `core-release-candidate-<attempt>` from the successful candidate run. Retain the authenticated run ID and attempt, `artifact.json`, the wheel, `requirements.txt`, and `release-manifest.json`. Match its `source` and `tree` to the delivery record. Compute SHA-256 over the wheel and recipe and compare each to the manifest. Qualify the installed distribution from those same files. Record the exact source, wheel digest and qualification evidence together for release approval.

The [#69 qualification receipt](https://github.com/kburson/aitm/blob/592d446910c127ddc0ad7452e54eb7c4450a25b3/.aitm/stories/000/69/retro/2026-12-12-69-candidate-wheel-qualification.json) records the original runner acceptance at source `29942f35b58d911a4d09a884757c84eb7390c0d0`, wheel SHA-256 `8b326e5cffce1509dc420e9ec9de81ddb943a3581b7d5ffac6d119a00d5c9f4c`. Package metadata can change wheel bytes. Obtain fresh evidence for the source being released.

## Observe an authorized release attempt

Once the release owner has separate authorization, supply the exact version, admitted source commit and independently approved wheel SHA-256 to the trunk workflow with `publish` enabled. It verifies the candidate bytes, observes a version tag such as `core-v0.1.0`, and reconciles the corresponding draft and assets by numeric ID. Conflicting evidence holds publication for investigation. An exact published release can be verified again.

If a dispatch response is lost, read the workflow runs and authenticated release state before considering another dispatch.

```sh
gh run list -R kburson/aitm --workflow core-release.yml --event workflow_dispatch \
  --limit 100 --json databaseId,displayTitle,status,conclusion,headSha,url
gh api --paginate '/repos/kburson/aitm/releases?per_page=100'
```

Match the full display title `Core publish <version> <source> <wheel-sha256>` against queued, active and terminal runs. Retain the run ID and attempt. Increase the run limit as needed. Observe both drafts and published releases for the version. Keep the operation on hold while the dispatch outcome remains ambiguous. An empty result requires further reconciliation. For a known unsuccessful attempt with a matching draft, verify its target and assets against the approved candidate before an authorized retry. Conflicting or partially uploaded assets require investigation.

The workflow artifact `core-observed-release-<attempt>` contains `observed-release.json`. It records the original publishing run, the release ID and URL, the peeled tag commit, the canonical manifest, and the authenticated asset IDs, sizes, SHA-256 and download URLs. Match it to the approval, reread the numeric release and assets, and hash the downloaded bytes. The exact release roster is the wheel, `requirements.txt`, and `release-manifest.json`.

[GitHub Releases API](https://docs.github.com/en/rest/releases/releases) · [GitHub release asset API](https://docs.github.com/en/rest/releases/assets)
