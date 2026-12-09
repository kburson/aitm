# Core legacy migration qualification

The qualification uses disposable Git repositories and separate clones. A
committed adoption declaration binds the store UUID, legacy root, exact
planning tip, numbering namespace and allowed deviations. The dry-run
reports unavailable output before that declaration exists. After it exists,
the dry-run predicts the same payload and file digests that fixture apply
will land. The migration receipt binds those digests and remains outside
the payload hash.

Run the installed paths and portable review tests from the source checkout.

```bash
uv run --locked --package aitm-core --group dev pytest \
  packages/aitm-core/tests/integration/test_v0_cutover.py \
  packages/aitm-core/tests/integration/test_review_import.py -q
```

The hosted suite uses the documented C46 projection of #1, #2 and #53.
It adds generated defect #70 and spike #71 fixtures, fixture declarations,
exact review bytes and estimate inputs. It compares original
events, archives, provider namespace, kind provenance and indexed queries.
A second clone recovers the original cutover. The fresh-history validator
refuses a changed declaration, forged receipt and an extra legacy commit.
Unknown, missing and contradictory kind evidence holds the planning ref.

Run the original-history witness explicitly with a local Git checkout
that contains the pinned objects. It reads the
`f7ad4bf57ea712ca02961ed3157718cd7ac865bc` legacy commit and
`e3f84d44d9f45d27174a876ad23aed73476dc939` tree without moving refs in that
checkout. Preview and apply still run inside their disposable fixtures.

```bash
AITM_C51_LEGACY_REPOSITORY=/path/to/local/aitm-checkout \
  uv run --locked --package aitm-core --group dev pytest \
  packages/aitm-core/tests/integration/test_v0_cutover.py \
  packages/aitm-core/tests/integration/c51_pinned_history.py -q
```

The local invocation qualifies original Git history alongside the
portable and native archive reconstruction. Hosted collection runs the
deterministic fixture tests.

The pinned input contains 590 story headers and 8,078 original occurrences.
The inventory retains 30 cutover blockers and 52 issuance blockers. The
qualification retains original review bytes and unresolved authority as
historical evidence. Production adoption and provider activation have
their own admission.

The original #1 and #2 witness reconstructed 12 portable review bundles
and five native histories. Four #2 bundles passed current native intake.
The current intake held #1's XPR because the historical bundle repeats a
native source reference. Its original versions remain reconstructable
from Git. Two legacy review start times stay unresolved.
