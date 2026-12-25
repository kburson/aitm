---
schema: "aitm.story/v0"
id: 1455
title: "[Epic] Deliver one real parent and story through installed AITM"
kind: "epic"
state: "plan"
issue: "https://github.com/kburson/aitm/issues/1455"
parent: 1
rank: 460
priority: "P1"
children: []
blocking: []
created: "2026-12-25T18:46:59Z"
estimate: {"agent-hours": 18, "size": "Epic"}
files: {"draft": null, "events": "events.jsonl", "design": ["design/delivery.md"], "plan": ["plan/index.md", "plan/delivery-checklist.md", "plan/delivery.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-25T19:03:02Z"
---

# [Epic] Deliver one real parent and story through installed AITM

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/plan/delivery.md)

Parent #1 · Enhancement · P1 · Rank 460

Deliver the five outcomes below. Preserve separate activation authorization and independent review. The original proposal is reproduced in full, including its point-in-time recommendations.

---

## The original #1402 MVP

**AITM should be able to use itself to deliver software.**

Imagine building a bicycle. We have tested the wheels, brakes, pedals and steering. We have also tested them together on a stationary stand.

What remains is to ride the bicycle down the street and demonstrate that it works.

We don't need to build a bicycle factory first.

## 1. What already works?

| Functionality | Current capability |
|---|---|
| Install AITM | ✅ Verified installation and detection of an outdated launcher |
| Read existing planning history | ✅ Successfully interpreted 9,846 of 9,849 events, preserving the remaining three |
| Create parent and child stories | ✅ Demonstrated in controlled environments |
| Enforce workflow rules | ✅ All 14 delivery checks exercised in controlled environments |
| Recover interrupted operations | ✅ Demonstrated without duplicate writes |
| Read GitHub Project information | ✅ Authenticated GraphQL access works |
| Detect incorrect Project values | ✅ Demonstrated |
| Deliver a complete parent and child | ✅ Demonstrated in a simulated environment |
| Deliver real work using installed AITM in its own repository | ❌ Outstanding |

The nine completed children and five resolved defects represent substantial working functionality. We should reuse all of it.

## 2. What is actually missing?

I inspected the current implementation again. There are two concrete technical gaps and one outstanding demonstration.

### Gap A — AITM cannot yet use its own planning records normally

Think of upgrading an application that uses an older database.

AITM understands the old records, but its current installation expects a newer storage format. The real planning branch lacks the required `.aitm/store.json` metadata.

The migration machinery already exists. We need to establish whether it can safely make the existing history usable.

[Installation requirements](https://github.com/kburson/aitm/blob/de361838e013d515e5b03465ed770abb936ccf3c/packages/aitm-core/src/aitm_core/setup/init.py#L326-L346)

### Gap B — AITM deliberately refuses real delivery operations

The existing GitHub delivery adapter explicitly refuses certain writes against `kburson/aitm` and Project 24.

That safety mechanism was intentional during development. We now need a narrowly authorized way to complete real delivery operations.

We do not need a general-purpose automation platform to accomplish that.

[Existing implementation](https://github.com/kburson/aitm/blob/de361838e013d515e5b03465ed770abb936ccf3c/packages/aitm-github/src/aitm_github/adoption.py#L225-L282)

### Gap C — Nobody has demonstrated real self-adoption

We need to use the installed application to deliver one useful piece of software from beginning to end, including its parent epic.

That is the demonstration the MVP exists to provide.

## 3. My proposed child stories

I propose **five children**, subject to confirming that the existing migration and delivery interfaces are sufficient.

These are preliminary estimates based on the functionality already delivered. They are not authorization to spend those hours.

### Child 1 — Make existing planning history usable

**Estimate: 3–4 agent-hours**

Acceptance criteria:

- Rehearse conversion using a disconnected copy of actual planning history.
- Preserve existing stories, relationships, evidence and all 52 issuance reservations.
- Demonstrate recovery and restoration without losing information.
- Produce a verified migration result ready for separately authorized activation.

### Child 2 — Enable authorized real delivery

**Estimate: 3–4 agent-hours, preliminary**

Acceptance criteria:

- Use the installed AITM workflow against the approved repository and Project 24.
- Support the minimum authorized issue and Project operations required for delivery.
- Reject unauthorized operations.
- Recover interrupted operations without duplicate writes.
- Preserve existing safety restrictions outside the approved scope.

This is the largest technical uncertainty. If the existing interfaces cannot support it within four hours, we stop and reassess before committing additional work.

### Child 3 — Activate AITM on its own repository

**Estimate: 2–3 agent-hours**

Acceptance criteria:

- Obtain explicit owner authorization.
- Back up and verify the current state.
- Perform the rehearsed migration.
- Verify that the installed AITM application recognizes its own repository, planning history and Project.
- Demonstrate that recovery remains available.

### Child 4 — Deliver one real story using AITM

**Estimate: 3–4 agent-hours**

Acceptance criteria:

- Select a small, useful piece of independently eligible work.
- Follow the installed workflow from planning through delivery.
- Verify applicable reviews, tests, CI and merge.
- Execute the 14 required delivery checks and terminal validation.
- Confirm independently that GitHub, Project 24 and planning agree.
- Retain native delivery evidence.

The actual feature implementation effort is separate and depends on the selected work.

### Child 5 — Deliver the parent epic using AITM

**Estimate: 2–3 agent-hours**

Acceptance criteria:

- Confirm that the real child was successfully delivered.
- Verify that missing or stale child evidence prevents parent completion.
- Complete the parent through the installed workflow.
- Verify all required delivery checks and independent readbacks.
- Produce the final evidence satisfying #1402 acceptance.

**When these children are delivered, #1402 must be deliverable without another implementation phase.**

## 4. Proposed delivery sequence

```text
Existing completed work
         │
         ├── 1. Prepare planning history
         │
         └── 2. Enable real delivery
                    │
          Both must be complete
                    │
         3. Activate AITM
                    │
         4. Deliver a real story
                    │
         5. Deliver its parent
                    │
             #1402 DONE
```

## 5. Estimated remaining effort

| Proposed child | Agent-hours |
|---|---:|
| Prepare planning history | 3–4 |
| Enable real delivery | 3–4 |
| Activate AITM | 2–3 |
| Deliver real story | 3–4 |
| Deliver parent epic | 2–3 |
| **Preliminary total** | **13–18** |

This includes verification and review effort, excluding external waiting, the selected feature's implementation and any currently unidentified engineering gaps.

**I cannot honestly guarantee that 13–18 hours will be sufficient.** The real delivery interface is insufficiently qualified to make that commitment. I would establish its feasibility before approving the full estimate.

## 6. What I would remove from this MVP

| Deferred capability | Reason |
|---|---|
| Separate public disposable repository | We already have extensive disconnected qualification. |
| Separate public disposable Project | The desired destination is Project 24. |
| Public disposable child issuer | Required by the proposed pilot architecture. |
| Additional synthetic blocker stories | Existing controlled tests cover the underlying behavior. |
| Automated PR creation and merging | Manual PR operations are sufficient for this MVP. |
| Generalized operator framework | One working installation is sufficient. |
| Reopen and reversal workflows | Subsequent delivery cycles can be addressed later. |
| Additional agent installation features | Already belong to later epics. |

Removing the separate hosted pilot requires an explicit amendment to the existing acceptance criteria. I recommend that amendment, provided the exact real operations can first be rehearsed safely on isolated copies.

## 7. My recommendation

Retain one simple definition of success:

> AITM has successfully managed and verified the delivery of a real story and its parent epic in its own repository using its installed software.

Everything else must justify its necessity against that sentence.

I recommend reviewing these five proposed children with Grok 4.7 High, specifically challenging whether each is necessary, achievable and sufficient before creating any of them.

**Nothing has been created, modified or authorized in this review.**

