# Core Git residual source triage

Observed on literal trunk `3b34a92163287bd1ac4c3490763c359b532b387d`. Scope here is the Git call boundary. The guard baseline classifies launch fingerprints and does not by itself prove the full caller inventory.

| Caller | What reaches Git | Proposed bounded migration and proof |
| --- | --- | --- |
| Committed policy resolution and routing | Policy selects raw `ls-tree`, ref-format checks, symbolic/direct ref state, object kind, and ancestry. | Separate committed regular tree entry and admitted revision operations from policy parsing. Check exact regular bytes in the existing Git object witness, plus fake direct-ref, wrong-type and ancestry denials. |
| Core store initialization | Setup chooses raw branch validation, symbolic HEAD, empty tree/root commit, and initial ref mutation. | Split setup discovery from atomic creation. Reuse an existing native Git ref witness and retain initialization outcomes with fake ports. |
| Publication request and lineage retention | Publisher selects raw object writes and reads and create-if-absent ref operations. | Keep request encoding and replay conflicts in policy. Delegate exact blob custody and immutable retention to the selected Git adapter. Reuse pinned object and atomic ref native witnesses. |
| Publication replay history | Publisher selects first-parent history and reads each exact commit subject. | Adapter provides immutable history facts while workflow owns subject interpretation, authorization and compare/restore. Use existing object/ancestry proof, plus fake replay cases. |
| Workspace reconciliation | Sync selects raw recovery ref reads and compares with retained revision. | Reuse exact ref reads and preserve conflict behavior with fakes. Keep current filesystem receipt owner in #764. |
| Repository methods in `store/objects.py` | Ten guard fingerprints include operations already owned by the selected Git repository adapter. | Review exact parser, output and adapter ownership before promoting each fingerprint. Do not count these ten as direct workflow calls. |

Keep scope and authority separate from the G11 native launch-budget blocker. Never add native workflow duplicates to demonstrate code paths already covered by the same production adapter.
