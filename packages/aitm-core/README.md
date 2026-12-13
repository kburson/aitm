# AITM Core

AITM Core is the local-first workflow engine for managing stories, plans, reviews, and delivery evidence in Git. It provides the `aitm` command and the `aitm_core` Python package.

See the [Core overview and installation tutorial](https://github.com/kburson/aitm/blob/trunk/docs/learn/core-overview.md) for requirements, wheel verification, and a first workflow.

## Delivery source inventory

An installed Core checkout can read a story's verified shared planning journal
with `aitm --json evidence delivery-source STORY`. Add `--commit SHA` to read
an exact ancestor of the verified shared tip. The inventory reports native
workflow states, event and operation IDs, timestamps, and lease observations.
It lists missing boundaries explicitly. A verified leaf terminal pins the
published close receipt and its exact delivery proof.

The inventory reports external qualification as unverified. Use it with a
separate recorder checkpoint and authenticated hosted activity when evaluating
coverage for Production Actual.
