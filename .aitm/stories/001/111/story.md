---
{
  "blocked-by": [],
  "blocking": [
    112
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/post-ci-source-review.md",
    "retro/2026-11-10-host-path-security.md"
  ],
  "id": 111,
  "issue": "https://github.com/kburson/aitm/issues/111",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M01] Host path security",
  "trips": []
}
---

# [M01] Host path security

[Issue](https://github.com/kburson/aitm/issues/111)

[GitHub issue #111](https://github.com/kburson/aitm/issues/111) · [Parent #100](../100/story.md) · [Accepted plan leaf M01](../100/plan/multi-project-usage-monitor-implementation-plan.md#m01-host-path-security)

**Required predecessors** None.

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M01. Host path security

**Files** Create `S/host_fs.py` and `T/test_host_fs_security.py`. Modify private-path validation and per-user guard location in `S/ledger.py`.

**Contract** `check_private_acl(target: Path | int, *, ancestor: bool = False) -> None` and `account_control_root(uid: int) -> Path` in `host_fs`. Keep Darwin ancestry rules and POSIX fd-relative checks. Use checked ctypes where the standard library lacks native ACL bindings. On Linux inspect access and default ACLs separately and use a stable UID-resolved account root independent of environment overrides.

- [ ] Write `test_private_acl_rejects_linux_default_acl_and_unknown_enforcement`, `test_pinned_path_rejects_symlink_and_wrong_owner` and `test_uid_guard_ignores_home_override`. Assert `0700` with a permissive default ACL fails and an unavailable ACL capability refuses state admission.
- [ ] Run the named file to show red. Implement the checked OS boundary and run green with `test_ledger.py`. Exercise real ACL enforcement on the qualified Linux volume. Commit only M01 paths.

[Reviewed design, estimate, plan and exact pickup](plan/jit.md) · [Independent review](plan/jit-review.md).

[Delivered verification and signed retrospective](plan/delivery-checklist.md).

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

