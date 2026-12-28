---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/370-native-engagement-backfill-20261119-383.json",
    "plan/2026-11-19-383-advisory-probe.md",
    "plan/2026-11-19-383-qualification.json",
    "plan/2026-11-19-383-qualification.md",
    "plan/reviews/2026-11-19-383-independent-source-review.md",
    "plan/trusted-pr-384.json",
    "retro/2026-11-19-383-delivery.md",
    "retro/2026-11-19-383-trunk-readback.json"
  ],
  "id": 383,
  "issue": "https://github.com/kburson/aitm/issues/383",
  "kind": "story",
  "origin": ".aitm/stories/003/371/plan/2026-11-19-371-portable-python-tia-findings.md",
  "parent": 370,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Implement an affected-test probe for the index, HEAD, and PR trees",
  "trips": []
}
---

# Implement an affected-test probe for the index, HEAD, and PR trees

[Issue](https://github.com/kburson/aitm/issues/383)

[GitHub issue #383](https://github.com/kburson/aitm/issues/383) · [Parent #370](../370/story.md) · [Accepted #371 finding](../371/plan/2026-11-19-371-portable-python-tia-findings.md).

Implement one read-only affected-test probe in Python for exact staged index, HEAD, and pull-request snapshots. Use Ubuntu as the reference and macOS as the same-source portability cross-check.

## Scope

- Resolve an explicit branch divergence point. Read index blobs and modes without including unstaged or untracked changes. Read a HEAD tree without consulting the index or working tree. Bind the PR base, head, and tested tree distinctly and refuse incorrect or ambiguous authority.
- Reuse the existing snapshot, Python file graph, and selection/inventory validation. Report exact input identities, platform-scoped pytest IDs, path-to-test witnesses and uncertainty. File-level evidence can cover an imported function through its owning module. Require additional evidence before narrowing within a module.
- Return the full applicable inventory when a safe narrow assignment cannot be established. Report unavailable when the exact input or required inventory is missing. Keep the probe advisory.

## Acceptance

1. Show a controlled direct and transitive source change. The selected tests and exact full Ubuntu control both catch a seeded regression. Preserve the compared endpoint, inventory, witnesses, and outcomes.
2. Show that index mode excludes unstaged and untracked edits, HEAD excludes local changes, and incorrect PR tree or parent identity is refused. Exercise renamed or deleted inputs across both graph sides.
3. Show an unresolved dependency that selects full, and missing inventory that refuses selection. Repeat with the same CPython source on macOS and explain platform-specific test inventory.
4. Deliver a reviewed probe receipt. Keep the hosted path map, workflow, merge authority, and #355 pinned advisory command in their existing roles. Hosted integration has its own later decision.

[Accepted #371 finding](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/371/plan/2026-11-19-371-portable-python-tia-findings.md) · [Parent #370](https://github.com/kburson/aitm/issues/370).

[Delivery sign-off](retro/2026-11-19-383-delivery.md) · [Merge PR #384](https://github.com/kburson/aitm/pull/384).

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

