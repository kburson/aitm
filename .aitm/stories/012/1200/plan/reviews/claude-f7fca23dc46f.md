[10:01:48]
VERDICT: PASS

I reviewed by reading only. I ran no tests, and the CI links are the supplied evidence, not something I verified.

## Scope fit (#1200)
The diff delivers what the plan assigns to #1200:
- Frozen records, ports and a pinned codec (`metrics/contract.py`, `metrics/codec.py`, `metrics/ports.py`).
- Golden fixtures with hand-written arithmetic in `test_metrics_contract.py`.
- v1/v2 selection guidance in `delivery-contract.md`.
- A v1 stays-v1 regression in `test_delivery_actual.py`.

Reducers, journals, rounding implementation and pricing are correctly left to #1201, #1202, #1206 and #1208.

## Independent checks
**Fixture arithmetic**, recomputed by hand:
- `pause`: 100 min cycle with 70 + 10 + 20 min.
- `reopen`: cycles [0,600000) and [1200000,1800000) give gross 30 min, closed gap 10 min and Actual 20 min.
- `coordinator`: 23.4M agent-ms / 3.6M ms = 6.5, and 3.6M + 19.8M overlap = 23.4M.
- `pairs`: concurrency 2. `parallel`: concurrency 6.
- The expected lists in `test_pinned_report_is_lossless` match the fixture measure order.
- The 180 ms → 0.0000 h and 540 ms → 0.0002 h half-even claims in the plan agree with the `delivery-contract.md` wording.

**Pydantic 2 / Python 3.13 semantics**, relevant to alleged bugs:
- Strict mode rejects `false` and `true` as int, so the `pickup_ms=False` case fails for the right reason. Lenient mode would have accepted it as 0.
- The JSON parser accepts duplicate keys with last-wins. `decode` still rejects them because `encode(report) != raw`. `decode_record` rejects them the same way through its re-encode check, which also enforces the `kind` and `version` envelope.
- `model_copy(update=...)` skips validation. `TrustedPin.model_validate` revalidates it because of `revalidate_instances="always"`, so the pin tests exercise real checks.
- `exclude_defaults` cannot drop `Fact.previous=None`, because it has no default. It also cannot drop `verified=0`, because the default is `None`.
- A `type X = Annotated[...]` alias combined with `|` works in 3.13. The PEP 695 generic `decode_record[T: Exchange]` is valid.
- `ValidationError` subclasses `ValueError`, so the `except ValueError` clauses are correct.

I found no alleged bug that actually follows from these semantics.

**Boundary logic** (`Report._windows` and `consistent`):
- Missing pickup or acknowledgment never yields a verified number or a zero.
- Verified `GROSS` and `CLOSED_GAP` need fully bounded cycles.
- Gaps are never bridged through an unknown cycle.
- Only the final open cycle extends to the cutoff.
- Verified Actual requires verified parked and user-only values summing exactly to W.
- Partial subtotals are bounded by the possible window.
- The Effort = wall + overlap checks hold for complete and partial combinations. I traced the `(1,1)`, `(3600002,1)` and `(0,1)` cases by hand.
- Concurrency is recomputed half-even at 18 places and needs a positive, complete Actual and effort at the same cutoff. Quantizing at 40 digits of precision cannot overflow within the 2^53 bounds.
- `Scope.rooted` correctly rejects self-parent, two-node cycles, duplicate children, a parent of the root and detached nodes.

Plan item coverage is complete: zero round trip, missing end, partial-with-verified, unknown fields and units, duplicate parents, cycles, untrusted pins, and v1 not decoding as v2. The "naive times" case is covered structurally, since only integer ms are accepted.

## No material blocker
I found no defect that corrupts evidence, passes an impossible report, or breaks a documented rule.

## Optional improvements
1. **`shared-batch.json`** has a verified root Actual and six unknown child efforts, but no verified root effort. Spec F's "one root observation" and plan #1205 ("parent effort exactly 60 minutes") would be better exercised by adding a root `effort` row. It would also exercise the attribution-versus-inclusive check next to unknown children.
2. **`Measure.subject`** is an untyped `Ref` shared by actor lanes, child stories and grant IDs. A story `child-2` could collide with an actor pseudonym under the same `(basis, view, subject)` key. Consider a typed namespace before #1203 and #1205 build on it.
3. **`Scope.tree`** is not tied to `parents`. A report digest does bind both, but `Fact` and `PlanRevision` scopes cannot be checked locally. A canonical tree-digest function would make "exact versioned membership tree" verifiable.
4. **`Decision`** has no invariant. For example, `admitted=False` could require reasons and `admitted=True` could forbid them. `Checkpoint`, `Decision` and the duplicate-assignment and `repeated cycle` branches have no direct negative tests.
5. **Rounding** (180 ms / 540 ms) appears in the docs only. AC3 says "define", which is met. A small shared Decimal helper or a doc-example test would make it executable before #1208.
6. **Closed gap** cannot be verified while the final cycle is open, even when earlier gaps are certain. This is conservative and acceptable. Say so in the doc if intended.
7. **`decode_record`** performs no authority check. The docstring says so. A distinct name, such as `decode_unauthenticated`, would reduce misuse risk.
8. **`rfc8785`** is not visibly declared in the diff, so I could not confirm it is an existing Core dependency. The passing wheel and installed-wheel jobs suggest it is, but it is worth confirming against the "no new runtime dependency" constraint.
9. **The `import json` inside `decode_record`** should be moved to module level.
