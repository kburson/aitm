# Cleanup decisions for the owner

**Recommendation — authorize a narrow import cleanup first.** Consider the validation helper separately if maintaining three copies has a real cost. Preserve the authorization boundaries. No file meets the evidence threshold for deletion or quarantine. This report proposes options only. #1442 has no approved implementation allowlist.

Baseline [6fb3d9018](https://github.com/kburson/aitm/commit/6fb3d9018b1bfb27c32b715683b2fd0d11de1340). The [audit evidence](README.md), [behavior comparison](overlap.md) and [authority review](authority.md) qualify these recommendations. Paths for Core start at packages/aitm-core/src/aitm_core. GitHub paths start at packages/aitm-github/src/aitm_github.

| ID | Owner decision requested | My recommendation | Reason |
|---|---|---|---|
| C1 | Should three Core callers import the workflow registry from its defining module? | Approve first | Same object, fewer dependencies on the managed implementation. |
| C2 | Should three GitHub permit types share one digest format check? | Optional, separate review | One repeated predicate, but only a few lines and different policy checks. |
| C3 | Should two managed writers share their authorization callback? | Defer | Five identical lines protect distinct writes. A common failure would affect both. |
| C4 | Should broker and housekeeping adapters leave the shipping package? | Keep pending evidence | Only tests referenced them in the scanned trunk graph. External contracts remain unresolved. |

## C1 · Use the existing owner of workflow builtins

**Scope.** Replace only the import source of WORKFLOW_BUILTINS in cli/lifecycle.py:37, recovery.py:240 inside _reopen_operation and reviews/activation.py:305 inside _local_basis. Import from aitm_core.machine.slots instead of aitm_core.managed.integration_resource. Keep the two lazy imports lazy. Preserve the existing re-export at managed/integration_resource.py:25, all registry contents, hosted handlers and provider behavior.

**Evidence.** [Fresh interpreter probes](imports.txt) confirm identity. Importing cli.lifecycle loads eight managed submodules. Importing machine.slots or cli.explanation loads two. Six additional modules are visible on the first path. That comparison identifies coupling and does not measure the result of an unimplemented patch. The re-export already works. A change could expose import-order assumptions or affect tests patching the forwarding module.

**Decision and validation.** Core maintainer approval required. Start with a cold-import and registry identity test. Record imported names before and after, including deferred calls. Compare ordinary promotion, demotion, review activation, evidence reopening and managed commands. Require unchanged registry order, outcomes and hosted refusal. Use the Core unit command and packaged walk below. Reject the change if dependencies do not improve or an import cycle appears. Revert the single import-only commit and rerun the same checks. Low expected risk. No dependency on C2.

## C2 · Share only the digest syntax predicate

**Scope.** Consider a private predicate named _is_digest64 in the existing GitHub source.py next to positive. Limit call sites to Permit.__post_init__ in provision.py:54, retire.py:61 and local_ready.py:63. Each currently requires exact str type and 64 lowercase hexadecimal characters. Keep field selection, check order, failure messages, error types, expiry, evidence, grant validity, journals, role and operation checks in their current owners. Do not merge Permit or Grant types. Do not change digest generation or receipt formats.

**Tradeoff.** A single definition reduces future drift. The three sites are short, and provisioning also validates a workflow digest. A broader shared validator could accidentally admit an invalid grant. Prefer leaving them alone if the helper adds more coupling than it removes.

**Decision and validation.** **Blocked until the provider maintainer approves and the implementing environment demonstrates access to the retained private replay.** The audit executor reproduced it. The published report alone cannot qualify a future change. Require matching inputs, a fresh baseline and a successful after-run. If any are unavailable, leave C2 untouched. Separate reversible slice after the C1 decision. Test empty strings, wrong lengths, uppercase, trailing newline, non-strings, subclasses and valid values at every existing field, asserting exact prior failures and zero fake sends on denial. Run both provider lanes and the matrix below. Revert this commit independently if acceptance changes. Moderate risk due to the authority boundary.

## C3 · Preserve separate writer decisions

The nested authorize functions at Core managed/incarnations.py:513 and managed/provision.py:656 are structurally identical. Each compares exact owner and change and returns registered authority. The closures capture different records and operate on different replay and publication paths. A common factory would save little and could bind a stale change. Keep both. To reconsider, require both contract owners, cross-writer refusal tests, retained operation conflict, lost-acknowledgement replay and a separate reversible proposal. Revert any future extraction if a foreign owner or changed write is accepted. No implementation scope today.

## C4 · Keep unresolved Python consumers visible

GitHub broker.py (proposal, retired, recover) and housekeeping.py (Projection, parse_table) have only repository test references in the indexed edges. Neither has a recorded contract retirement. Preserve both in place. Before proposing isolation, obtain maintainer and downstream confirmation, inspect private launcher versions and distribution imports, identify migrating callers, and retain negative controls. A future independently authorized isolation would require an import and wheel compatibility report plus restoration of the prior wheel and routes on regression. No quarantine or deletion is authorized. Exclude issuance.py from this shortlist because the retained offline launchers call both issuers.

## Gates for any future slice

1. Record owner decisions against stable IDs, pinned audit and exact symbols. Recheck drift and unresolved dependencies. Approve the affected tests explicitly. Exclude history, offline branches, signed evidence, installation anchors, #1249 experiments, new authority and unrelated rewrites. Block a slice if its fixture or consumer evidence is missing.
2. Require independent design and patch-plan review before editing. Use the [shared verification matrix](../../../1440/plan/cleanup.md#shared-verification-matrix) on both revisions. The following commands are the minimum starting points in the corresponding clean environments.

```sh
python -m pytest -q packages/aitm-core/tests/unit
python -m pytest -q 'packages/aitm-core/tests/integration/test_core_walk.py::test_complete_cli_walk[packaged]'
python -m pytest -q packages/aitm-github/tests/test_ordered.py packages/aitm-github/tests/test_project24.py
```

3. Recheck both wheel contracts, recovery, offline parent and child, fake sends and downstream consumers. Compare normalized outputs and expected skips. Require authenticated CI and independent review of the exact tree. Rehearse reversal in disposable state and verify after merge. Stop on the first unexplained change. Implement nothing if all options are declined.
