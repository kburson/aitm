---
story: 1449
level: "xpr"
artifact_path: ".aitm/stories/014/1449/design/repair.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1449-design-xpr-01"
artifact_digest: "sha256:c5a0a6a911ed36faaa986e45d768a73dceb1deaaf4b9baa4963656752976f1ff"
finding_ids: ["F1"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Kind: design  
Digest: `c5a0a6a911ed36faaa986e45d768a73dceb1deaaf4b9baa4963656752976f1ff`

Design text only. No implementation is required in this round.

## F1 — Lost-response success is not decidable

The consumed-claim path is the defect. The comparison token is not fixed, so a literal reading can hold forever after a successful Status SET, or treat the wrong read as success.

`BacklogReader.observe` exposes `revision` as the signed Owner acknowledgement. `_matches` accepts only Status Backlog and `totalCount == 2`. The fixed `QUERY` does not select `updatedAt`. A Status-only SET leaves that Owner revision unchanged. `verified()` must stay unable to discharge a Core pending action from this evidence.

The design adds `updatedAt` for versioned comparison, then requires a “complete independent Backlog read with changed version” plus the published Owner revision. Those names collide with the #1448 observation.

Define one raw record that is not `observe` or `verified()`: Status option id, Owner revision, and item version. Define item version once, as raw item `updatedAt` or the installed digest of `updated_at`, item id, and the Status cell, and use that definition everywhere.

The mapping of the published Backlog state is the only Backlog option id. The pinned Dev option id is the only other accepted id. The two ids are distinct.

- No claim; Status is that Backlog id; Owner revision equals the published projection; item version equals the pinned Backlog version: zero sends, no consume.
- No claim; Status is the pinned Dev id; Owner revision matches; item version equals the pinned Dev version; grant, expiry, writer, and exclusivity recheck: consume once, matching durable readback, recheck, then one non-retrying SET of the mapped Backlog id.
- Consumed claim; stored digest matches; Owner revision still matches; Status is the mapped Backlog id; item version differs from the pinned Dev version; authority still valid: observe only, do not send, then the evidence commit.
- Every other case, including unchanged Dev version, a third option, a changed Owner revision, digest mismatch, or incomplete readback: hold, no send, no overwrite. A consumed unsent claim stays pending.

## Other material findings

None. Live refusal, unchanged writers, registration, and Core, expired-grant refusal, no generic setter, no other fields, no receipt authority, no closure, no hosted work, no force overwrite, cooperative exclusivity, consume-before-send, isolated evidence on #1437 child 2, and leaving #1402 open match the story and the supplied code. Fixture hashes and the failing baseline are later proof obligations.