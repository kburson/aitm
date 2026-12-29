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

## Retain spike findings

Use the spike's bound research worktree and source commit. Keep temporary
resources in a fresh `.aitm-prototype-<story>` directory at its root. Put
the experiment in a nonempty regular file named `prototype` inside it.
Keep the authored findings at a separate bound attachment path. Record the
experiment before disposal as a UTF-8 JSON object with these nonblank strings.

| Field | What to record |
| --- | --- |
| `question`, `input` | The question and relevant inputs |
| `experiment`, `stop_condition` | What ran and when to stop |
| `baseline` | The exact bound research commit |
| `prototype_sha256` | Lowercase SHA-256 of the prototype file |
| `consumer` | The design or plan that will use the results |
| `observations`, `limitations`, `implications` | What happened, limits and consequences for that consumer |

Run `aitm deliverable add` with the story, binding, generation, session and
attachment path. Verify registration and publication, then remove only your
own temporary directory using workspace cleanup. Stop if ownership or
publication is uncertain. Leave the attachment intact. Run
`aitm deliverable validate` with the same credentials in the configured
validation phase. Any remaining directory entry, including a dangling link,
blocks validation. Old registrations without verified prototype evidence
require a fresh attempt for new delivery.

Keep the directory absent through independent review, archive delivery and
agent signoff. In the consuming plan, cite the delivered spike, retained
attachment path and digest. Check those bytes before using the implications
and include the limitations. Deliver any production change separately.

## Record a defect report

Before accepting a correction plan or starting implementation, use the defect
ID and one complete JSON report. For example, for defect 16 affecting story 18
with investigations 20 and 21, substitute the actual failing Git revision and IDs.

```sh
aitm --json link 16 --defect-evidence '{"affected":18,"revision":"0123456789abcdef0123456789abcdef01234567","expected":"The saved value persists","observed":"The field is empty","reproduction":"Save a value, then reload the form","investigations":[20,21]}'
```

Check publication and read back `relationships.defect_evidence` with
`aitm --json show`. The affected story must have an open attempt or a delivered
disposition. Each investigation must be an open or delivered spike. These links
leave the targets, parentage and ordinary blockers intact. Investigation links
participate in cycle checks. Recording a revision does not prove investigation
coverage. To correct a report, submit the complete replacement before plan
acceptance. The earlier report remains in history.
