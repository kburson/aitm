# Actual Delivery Time Implementation Plan

> For agentic workers: Use the executing-plans skill and verify each test before and after implementation.

**Goal** · Project Actual as eligible delivery time for AITM stories and epics.
**Architecture** · Calculate the delivery measure from pinned lifecycle and timing evidence in the planning projector. Publish a versioned measure next to independent legacy effort and clock data. Use the exact same measure for dashboard and board projections.
**Tech stack** · Python, standard library interval arithmetic, existing timing receipts, GitHub Projects, offline dashboard.
**Spec** · [Approved design](../specs/2026-12-10-actual-delivery-time-design.md).
**Story** · [#1141](https://github.com/kburson/aitm/issues/1141).

## 1. Project delivery time

- [x] Test the 240-minute example and overlapping parking and user exclusions. Assert that CI, local tool and reviewer work are included once, that open work has no final Actual, and that an incomplete historical wait record cannot produce a complete value.
- [x] Add `project_delivery(tree, facts)` in `tools/story_dashboard/delivery.py`. Expose Actual, gross elapsed, parking, user pause, and role-scoped review evidence. Evaluate closed delivery periods, excluding time between close and reopen. Use bounded delivery windows as positive coverage and keep model-only histories out of fallback Actuals.
- [x] Test and project inclusive epic delivery by unique child/direct contributions, with a close cutoff, ancestry coverage, and a separate calendar measure. Verify nested and parallel cases.

## 2. Expose and validate the measure

- [x] Test and project a versioned Actual in the snapshot and dashboard. Keep legacy effort separately available, render parking and calendar breakdowns, and validate both new and historical snapshots.
- [x] Add the delivery estimate basis to Core CLI and planning parsing while preserving persisted clock and effort estimates. Verify scope and coverage before calculating variance.
- [ ] Integrate the evidence contract with completion and the epic reporting path. Preserve immutable close records and independent review and cost attribution.

## 3. Verify event capture

- [x] Validate the native journal's exact sequence and prefix bytes. Prove that an identical replay is idempotent and that a dropped or changed event invalidates the dependent timing projection.
- [ ] Connect durable harness checkpoints to the authoritative producer cursor and open-request inventory. Capture pickup, block, unblock, handoff and completion through the real enrolled harness. Simulate a dropped final notification and restart to prove missing tail detection and replay. Receipt formatting alone cannot qualify a producer.

## 4. Qualify upgrade and board projection

- [x] Document the timing receipt, authority and history rules. Provide a dry-run board projection that derives hours and coverage from the versioned snapshot, preserves legacy effort, and identifies rows requiring review or safe clearing.
- [ ] Run the isolated dashboard and Core tests and rebuild a pinned planning snapshot. Verify representative deliveries and evidence gaps. Obtain independent review of the proposed source before rollout.
