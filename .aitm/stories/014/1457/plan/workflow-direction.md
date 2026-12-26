# Workflow direction · 26 December 2026

The owner corrected the assumption that creating a child requires a parent in Dev. That restriction came from the #1455 and #1457 plans and the configured GitHub adapter in #1462. It is withdrawn. This direction supplements [the product architecture](../../../000/1/design/product-requirements.md). The earlier refusal is accurate for the tested version only.

Users choose the number, names, labels and sequence of states and select guards and actions. A workflow may omit Dev. Tests should follow the configured steps, observe guard results and check the effects of selected actions. Keep tests of a particular profile separate from the engine and provider contracts.

The corrected eight-state default is `backlog` → `refine` → `ready-for-plan` → `plan` → `dev` → `test` → `review` → `done`. No successor is required by the epic planning check. This records intended behavior. The repository's existing hosted profile differs.

For that default, an epic may reach planning with no children. The epic cannot finish planning until every planned child is at the configured readiness checkpoint with scope from the epic plan, size, estimate and priority. The workflow can authorize creation, linkage and refinement before the epic leaves planning. Readiness for child work and authorization to create records are distinct.

No change to live authority, budget or other features. A disconnected exercise cannot establish hosted behavior.
