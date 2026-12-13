# Verify a published Core release

The read-only checker takes an independently approved version, released source commit and wheel SHA-256. It retrieves the observed receipt from the exact successful publishing workflow attempt, rereads the live GitHub release and tag, and hashes the released wheel, requirements recipe, and canonical manifest before installing anything. It runs the full C59 installed suite from the approved source's Git archive. The published release owner supplies the exact authorization and receipt under #72.

## Confirm the receipt and request

Retain the original #72 authorization. Record the successful receipt-producing workflow run and attempt, the numeric artifact ID of `core-observed-release-<attempt>`, and the SHA-256 of its raw `observed-release.json`. A successful replay can supply the artifact when the original attempt published the release and then failed to retain its receipt. The verifier independently reads the original attempt's reconciliation step and matches the live release body to that original run.

Use these keys for the local request. Replace the example identities with the retained approval and observation.

```json
{
  "version": "0.1.0",
  "source": "<full approved Git commit>",
  "wheel_sha256": "<independently approved wheel SHA-256>",
  "run": 123,
  "attempt": 1,
  "artifact_id": 456,
  "receipt_sha256": "<SHA-256 of the raw observed-release.json>"
}
```

## Hosted Linux and macOS

Run **Verify published Core** on `trunk` with the same fields. The workflow calls the run and attempt inputs `receipt_run` and `receipt_attempt`. Its verifier uses read-only Actions and Contents permissions. Only the staging step receives an API credential. The installed suites run in a separate configuration environment.

Retain `core-published-hosted/hosted.json` and both per-platform reports. They must describe a single approved release, receipt artifact, observer checkout, wheel, dependency recipe and harness. The run reports hosted qualification. The release owner still needs the named laptop and C50 evidence for #72.

## Named reference laptop

Use a clean checkout at the hosted report's exact `observer_controller` commit with full history containing the approved source. The named Darwin reference lane requires the original C51 Git history repository selected during #69. Use the normal installed performance budgets and select that repository through `AITM_C51_LEGACY_REPOSITORY`. GitHub authentication is needed for staging only.

```sh
export AITM_C51_LEGACY_REPOSITORY="$original_c51_repository"
uv run --locked --package aitm-core python -m pytest -q   packages/aitm-core/tests/packaging/test_published_release.py   --release-manifest "$request" --release-report "$receipt"   --release-controller "$observer_commit" --release-reference-laptop
```

Keep the resulting JSON. It records whether the C59 reference mode ran and includes its additional `reference_legacy` suite. Match the request, release ID, original run, receipt attempt and artifact, observer, test manifest, harness, and wheel hashes to the hosted evidence. Missing or conflicting evidence keeps qualification pending.

[Published release workflow](core-m1.md) · [Reference performance budgets](../learn/core-performance.md)
