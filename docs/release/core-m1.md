# Core M1 release workflow

The Core release workflow prepares a versioned wheel and hash-locked qualification recipe. GitHub Releases is the distribution surface. #70 delivers the workflow and candidate handoff. #72 owns the first authorized live publication.

## Prepare and qualify the candidate

A same-repository pull request runs **Core release candidate** against GitHub's synthetic merge commit. After the release source lands on trunk, independently qualify the exact source. In **Core release** on `trunk`, supply the Core package version and full source commit with `publish` off. The workflow admits only a commit reachable from its trunk controller and runs C59 in an archive of the admitted source.

Download `core-release-candidate-<attempt>` from the successful candidate run. Retain the authenticated run ID and attempt, `artifact.json`, the wheel, `requirements.txt`, and `release-manifest.json`. Match its `source` and `tree` to the delivery record. Compute SHA-256 over the wheel and recipe and compare each to the manifest. Qualify the installed distribution from those same files. Record the exact source, wheel digest and qualification evidence together for release approval.

The [#69 qualification receipt](https://github.com/kburson/aitm/blob/592d446910c127ddc0ad7452e54eb7c4450a25b3/.aitm/stories/000/69/retro/2026-12-12-69-candidate-wheel-qualification.json) records the original runner acceptance at source `29942f35b58d911a4d09a884757c84eb7390c0d0`, wheel SHA-256 `8b326e5cffce1509dc420e9ec9de81ddb943a3581b7d5ffac6d119a00d5c9f4c`. Package metadata can change wheel bytes. Obtain fresh evidence for the source being released.

## Observe an authorized release attempt

Once #72 has authorization, supply the exact version, admitted source commit and independently approved wheel SHA-256 to the trunk workflow with `publish` enabled. It verifies the candidate bytes, observes a version tag such as `core-v0.1.0`, and reconciles the corresponding draft and assets by numeric ID. Conflicting evidence holds publication for investigation. An exact published release can be verified again.

If a dispatch response is lost, read the workflow runs and authenticated release state before considering another dispatch.

```sh
gh run list -R kburson/aitm --workflow core-release.yml --event workflow_dispatch \
  --limit 100 --json databaseId,displayTitle,status,conclusion,headSha,url
gh api --paginate '/repos/kburson/aitm/releases?per_page=100'
```

Match the full display title `Core publish <version> <source> <wheel-sha256>` against queued, active and terminal runs. Retain the run ID and attempt. Increase the run limit as needed. Observe both drafts and published releases for the version. Keep the operation on hold while the dispatch outcome remains ambiguous. An empty result requires further reconciliation. For a known unsuccessful attempt with a matching draft, verify its target and assets against the approved candidate before an authorized retry. Conflicting or partially uploaded assets require investigation.

The workflow artifact `core-observed-release-<attempt>` contains `observed-release.json`. It records the original publishing run, the release ID and URL, the peeled tag commit, the canonical manifest, and the authenticated asset IDs, sizes, SHA-256 and download URLs. Match it to the approval, reread the numeric release and assets, and hash the downloaded bytes. The exact release roster is the wheel, `requirements.txt`, and `release-manifest.json`.

[GitHub Releases API](https://docs.github.com/en/rest/releases/releases) · [GitHub release asset API](https://docs.github.com/en/rest/releases/assets)
