# #1402 · Delivery coverage review

[Design correction](../../design/coverage.md) · [Proposed child graph](../coverage.md) · [Hosted admission](../m4/index.md)

Formal direct XPR under the same owner-selected procedure. Codex GPT-6 author and responder, effort unknown. Independent Grok 4.7 High per artifact via CLI 1.0.112. Manual assurance. Review does not create stories, change Project 24, grant authority or release the epic.

- [plan verdict](../../plan/reviews/1402-plan-xpr-20261225T1624Z-replan/reviewer-response-2.md) · [validation](../../plan/reviews/1402-plan-xpr-20261225T1624Z-replan/validation.txt)
- [design verdict](../../design/reviews/1402-design-xpr-20261225T1624Z-replan/reviewer-response-3.md) · [validation](../../design/reviews/1402-design-xpr-20261225T1624Z-replan/validation.txt)

## Owner decision pending

**The existing epic plan is invalid.** The original 9/9 result omitted required work. Do not use it to authorize delivery. The graph below is proposed, and no row has a live issue ID yet. Use this as the expected inventory when creating and verifying the approved records. The #1402 hosted pilot has no dependency on installation epic #1267.

| Rank | Key | Proposed title | Finish prerequisites | Hours |
|---:|---|---|---|---:|
| 100 | H1 | Issue and recover one public plan-entry child offline | #1399, #1400, #1445–#1449 | 4 |
| 110 | H2 | Verify public Project membership, links and signed Backlog reads offline | H1 | 4 |
| 120 | H3 | Verify the full installed public workflow under network denial | H2 | 4 |
| 130 | H4 | Secure the setup and retirement window and prove restoration | H3 | 3 |
| 140 | E1 | Cover aborts and verify retirement of the disposable pair | H4 | 2 |
| 150 | H5 | Establish and verify the approved public pilot | H4, with E1 active | 3 |
| 160 | H6 | Create and verify the hosted graph and native subjects | H5 | 4 |
| 170 | H7 | Deliver the hosted leaf and verify recovery | H6 | 4 |
| 180 | H8 | Verify and deliver the hosted parent | H7 | 3 |
| 190 | H9 | Audit the successful hosted cycle and retirement | H8, E1 | 2 |
| 200 | R1 | Select and authorize real work independent of the release wave | H9 | 3 |
| 210 | R2 | Verify real-target bindings and least privilege offline | R1 | 4 |
| 220 | R3 | Classify history and prove deterministic migration and restoration | R2 | 4 |
| 230 | R4 | Execute and independently verify the approved migration | R3 | 4 |
| 240 | R5 | Establish real native subjects and verify parent Dev first | R4 | 3 |
| 250 | R6 | Verify one real native leaf delivery | R5, selected leaf | 4 |
| 260 | R7 | Verify one real native parent delivery | R6, selected parent | 3 |
| 270 | C1 | Reconcile all acceptance evidence and prepare verified closure | R7 | 2 |

Approval sought for planning records only, including 18 Backlog children under #1402, priority P1, native relations and matching Project 24 fields. Expected roster after reconciliation is nine Done and eighteen open. Preserve historical dependency links. E1 must start before H5, remain available through the pilot and retire the pair even on an early abort. H9 requires successful delivery and retirement. R1 must bind the external real subjects before their verification rows become eligible. Their actual delivery effort is additional and remains unknown. Each issue must inherit the applicable [binding design conditions](../../design/coverage.md) and [plan acceptance tests](../coverage.md) explicitly. No live pilot, implementation, migration or new real subject is authorized by this inventory.

[Graph check](graph-check.txt) · [Checker](check-graph.py) · [Review checkpoint](https://github.com/kburson/aitm/commit/0f077042723f910cd8644fbda2782f8e7a708a38)

The checker accepts a planning checkout as its sole argument and checks the proposal against the original roster before issuance. The exact plan passed in round 2. The design passed in round 3 after specifying the real completion records, offline scope, active retirement coverage and terminal evidence. Both artifacts carry the same keys, finish edges and estimates. One prelaunch directory error occurred before any provider invocation. Its request was byte-identical to the first design round.

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 248097 | 8832 | 16874 | 20371 | 0.0545326 | unknown |
| Grok 4.7 High design round 2 | 275159 | 8832 | 45693 | 22783 | 0.07905 | unknown |
| Grok 4.7 High design round 3 | 176058 | 54400 | 32682 | 14938 | 0.06194528 | unknown |
| Grok 4.7 High plan round 1 | 229230 | 8832 | 19031 | 19673 | 0.05457544 | unknown |
| Grok 4.7 High plan round 2 | 199333 | 27776 | 31031 | 17285 | 0.0610844 | unknown |
| Known subtotal | 1127877 | 108672 | 145311 | 95050 | 0.31118772 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.
