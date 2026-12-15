# Private AITM history 0.1.0

Use the Python API in a private Python 3.13 environment with Core 0.1.0 and the exact aitm-github 0.1.0 legacy reader. Keep this environment separate from the newer hosted provider. Verify wheel SHA-256 values before installation. The history workflow builds both pins and exercises only synthetic fixtures. No active host access, native state writes, training or public deployment is part of this package.

## Trusted acquisition

The owner supplies the canonical public source, an inclusive UTC creation cutoff and a private, single-writer workspace outside any repository. Use mode 0700 directories and 0600 files. Keep the capture bundle, exported stories, title and timing evidence restricted. The only shareable validation result is the fixed-schema aggregate returned by successful replay. It includes counts, reason codes and digests. Keep any later M8 reader inside the same retention boundary.

Call intake.handoff with the original sanitized #525 receipt and independently verified Core and adapter wheel bytes. This validates the exact legacy predicate proof. It cannot establish full live coverage. The trusted transport pins api.github.com, authenticated GETs for the public source, raw JSON media type, no redirects, bounded retries and rate-limit handling. It must refuse errors and incomplete responses. No credentials belong in the evidence.

Pass intake.capture(cutoff, before, get) the inventory in creation order and a read-only callable accepting a path relative to /repos/kburson/ai-task-manager. Return (decoded_json, proof) where proof contains path, sha256 of response bytes and more from the next Link. The empty path selects the repository. Use the same order, page size 100 and state all for both independent issue inventories. Each entry includes id, number, comments, created_at, updated_at and pr (boolean). The bulk reader uses the pinned adapter's record and predicate logic. It inspects all pages, including when one issue exceeds the adapter's single-selection limit. It retains only issue records, case-sensitive literal Timing Log comments, identifiers, page hashes and coverage. Never persist raw response pages. Hashes attest the original reads and cannot reconstruct excluded material.

Use intake.combine(data, after, cross) to reconcile the second inventory and an independent GraphQL census keyed by decimal issue number. Each value contains issue_id, total and ids for all in-scope comments, with exhausted pagination. A trusted coordinator must check the GraphQL repository ID and filter later creations on the same cutoff. Preserve private staged parts until readback succeeds. Resume from unchanged, verified staged pages only or acquire a new capture. A revision change during collection, missing page or unresolved count or identity mismatch stops promotion. REST summaries can differ from the two exhaustive connections. Such issues remain held. The fixed cutoff cannot reconstruct prior edits, deleted material or approval history.

## Preview and publish

A trusted operator seals the reduced bundle with archive.pin, stores it separately from its authenticated expected digest, and records the reviewed preview manifest digest. Digests use SHA-256 over UTF-8 JSON sorted by key, compact separators, non-ASCII preserved, no non-finite values. Adapter metadata uses its own RFC 8785 contract. Never accept a replacement pin supplied by the data under review.

```python
from aitm_history import archive

preview = archive.preview(bundle, trusted_capture_pin)
summary = archive.publish(
    private_root, bundle, trusted_capture_pin, reviewed_manifest_pin,
    receipt_525, core_wheel_bytes, adapter_wheel_bytes,
)
assert archive.replay(private_root, bundle, trusted_capture_pin,
                      reviewed_manifest_pin) == summary
stories = archive.read(private_root, reviewed_manifest_pin)
```

The manifest digest names the snapshot directory. It contains manifest.json and records.json. Atomic rename publishes a new snapshot. An existing destination must verify exactly. If interrupted before rename, retain the staged data privately and retry with the same pins. A conflicting or incomplete destination requires operator resolution. Compare two verified record sets with archive.compare. Pass None for unknown coverage. A separate capture and separately reviewed pin record corrections, leaving previous snapshots intact.

The versioned manifest binds schema, parser, dependencies, source, capture digest, ordered record digests, unsupported inputs and validation counts. Each imported record retains source and revision references, estimate line and phase, historical outcome, timing source and row numbers, actor and measurement scope, coverage and exclusion reasons. A second authorized reader must rerun replay against the original private bundle and verify the identical receipt. Consumers only receive the private root through the owner.

## Eligibility

Only explicit whole-line hour estimates and recognized zoned Timing Log tables are parsed. Unknown units never become hours. Row seconds are source observations. They are not training labels. Unproved chronology, competing logs, inconsistent boundaries and missing actor or attempt evidence keep actual_seconds null. The synthetic positive fixture uses separate independent approval of both revisions, actor, phase and attempt. Live v1 import has no independent approval source. Every live row is held. A reproducible corpus does not imply a sufficient training sample. M8 owns comparability and any later admission decision.

## Custody and Core compatibility

The coordinator owns staging and recovery of acquisition inputs. The in-memory capture function never persists the bundle. The coordinator must write archive.encoded(bundle) privately before export and reload it against the independently retained digest. Temporary export directories may be removed after exceptions. Retry from the retained capture. Keep a backup under the approved retention policy. Atomic visibility alone does not guarantee durability after power loss.

The installed package check hashes the source payloads of the pinned Core and adapter wheels. It excludes generated bytecode and installer metadata. Use a fresh trusted environment. The reader checks these hashes as well as strict manifest and story schemas. The producer must also verify the original wheels and #525 receipt before promotion.

A legacy issue ID is external, even when its number coincides with a native StoryRef. No direct native Estimate or OutcomeRecorded is created. Legacy evidence cannot establish the required native workflow revision, effort basis, size, priority and attempt. The Core fixture checks the corresponding released types and v0 event inventory independently. The synthetic attestation fixture tests an earlier timestamp on a fabricated closed issue. It never enters the public-source schema or the archive. Current closed issue timestamps alone cannot prove a pre-work estimate.
