---
{
  "blocked-by": [
    111
  ],
  "blocking": [
    113
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/ext4-publication-proof.md",
    "plan/delivery-checklist.md",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "retro/2026-11-10-atomic-filesystem-operations.md"
  ],
  "id": 112,
  "issue": "https://github.com/kburson/aitm/issues/112",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M02] Atomic filesystem operations",
  "trips": []
}
---

# [M02] Atomic filesystem operations

[Issue](https://github.com/kburson/aitm/issues/112)

[GitHub issue #112](https://github.com/kburson/aitm/issues/112) · [Parent #100](../100/story.md) · [Accepted plan leaf M02](../100/plan/multi-project-usage-monitor-implementation-plan.md#m02-atomic-publication-and-restore-operations)

**Required predecessors** [M01 #111](../111/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M02. Atomic publication and restore operations

**Files** Extend `S/host_fs.py` and add `T/test_host_fs_publication.py`. Move native call sites in `S/scopes.py`, `S/service.py`, `S/export.py`, `S/backup.py` and `S/install.py` onto it.

**Contract** `publish_noreplace(src_dir: int, src: str, dst_dir: int, dst: str) -> bool` and `exchange_entries(src_dir: int, src: str, dst_dir: int, dst: str) -> None`. Keep exclusive file and directory publication, collision replay, atomic restore exchange and parent directory fsync. Probe `RENAME_EXCHANGE` separately because #102 exercised `RENAME_NOREPLACE` only.

- [ ] Write `test_existing_destination_survives_noreplace`, `test_directory_exchange_and_durability` and `test_unsupported_primitive_fails_without_replacement`. Assert EEXIST preserves both inode identities and a refused exchange leaves the original store intact.
- [ ] Run red. Wire native Darwin and Linux operations through checked ctypes bindings. Run green with `test_scopes.py`, `test_export.py` and `test_install.py`, including real supported filesystem runs. Commit M02.

[Reviewed design, estimate, plan and exact pickup](plan/jit.md) · [Independent review](plan/jit-review.md) · [Delivery checklist](plan/delivery-checklist.md).

[Delivered verification and signed retrospective](plan/delivery-checklist.md#delivery-and-sign-off).

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

