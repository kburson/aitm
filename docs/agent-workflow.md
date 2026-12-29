# Deliver a story with AITM

## Inspect the story first

Run from the repository or a linked worktree. Use the installed CLI and the
existing installation. Replace `1493` with the requested story number.

```sh
command -v aitm
common=$(git rev-parse --path-format=absolute --git-common-dir)
anchor="$common/aitm/store-anchor.json"
aitm --json show 1493 --anchor "$anchor" --refresh
```

Refresh can contact the remote and update local refs. For a read-only snapshot,
run the same setup and use this command instead.

```sh
aitm --json show 1493 --anchor "$anchor"
```

Report the title, lifecycle state, pinned planning **commit** after `at`, and
freshness from the evidence. The tree hash identifies content. A snapshot alone
cannot prove live freshness. Before changing state, require fresh code policy and
verified shared planning. Check [repository policy](../aitm.user.toml),
[workflow](../aitm-workflow.toml), the assignment, scope, rank and dependencies.
Resolve discrepancies before proceeding. Leave the preservation checkout alone.
Never edit planning refs, journals or receipts by hand or run legacy writers.

## From intake to pickup

1. Reuse an existing story and its history. For authorized new work, use
   `aitm draft new` and graduate the draft through the scoped GitHub connection.
   Retain the issued number. A standalone story needs no parent. For planned
   children use the accepted parent plan entry and preserve its lineage.
2. Describe the outcome and acceptance criteria. Bind the planning paths and
   sync authored documents through AITM. Obtain independent design review and
   record acceptance. Refine size, estimate, priority and blockers. At Plan,
   obtain separate independent review and acceptance of the exact plan and
   source baseline. Follow the configured guards for the item being delivered.
3. Use a dedicated worktree and a draft PR against the approved target.
   Release the clean planning binding, bind the implementation attempt and
   record current JIT coverage for its generation and source. Have the
   authorized operator run `aitm managed pickup`. Verify Dev, the assignment
   and publication before editing. An open PR alone grants no assignment.

## From Dev to Done

- Limit edits to the accepted scope. Prefix commits with the story number,
  for example `[#1493]`. Run focused checks and `aitm test`. Verify the
  configured result and [hosted CI](ci.md) for the candidate.
- Obtain independent source review of the exact base, head and tree. Promote
  to Review and record the passing review through AITM. Recheck the candidate
  before merge and renew affected checks after any change. Avoid automatic
  issue closure. Verify the merge parents and tree, then record delivery with
  `aitm deliver`.
- The responsible agent runs `aitm signoff` with the retrospective and evidence.
  Verify the terminal receipt, Delivered disposition, shared publication,
  empty pending list, closed issue and Project Done. Check the linked PR,
  estimate, actual time, cost coverage, blockers and child status. Preserve
  unknown costs. Release clean bindings and remove only verified merged worktrees
  and branches. User acceptance is a later release decision.

## If a step stops

Hosted commands need an authorized connection scoped to the operation.
See [Core and hosted sessions](learn/core-overview.md) and
[housekeeping](learn/housekeeping.md). If the installation, anchor or session
is missing, report the blocked step. Preserve the story, branch, binding,
generation, operation ID and evidence. Check the command result, including
nested `result`, publication and pending actions. Reconcile against fresh AITM
and independent provider reads before using the indicated recovery or retry.
Never repeat an uncertain write, invent evidence or mark Done manually.
