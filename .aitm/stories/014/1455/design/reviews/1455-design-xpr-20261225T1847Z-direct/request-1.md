Formal direct XPR kburson/aitm #1455 design round 1. Independent Grok 4.7 High reviewer, Codex author/responder. No tools or delegation. Assess exact design SHA256 de030d2e90551263120157f7cf29be4cf00c460646a8f425977ae70d27f4f94d below for material correctness, evidence and scope. Decide independently. Return ACCEPT or REVISE naming kind and exact digest, open finding IDs with reasons or explicitly none, under 400 words. Require all material findings closed. Document reviews precede implementation. Evidence reviews assess whether reported outcomes including any hold are justified.
TARGET START
# #1455 · Use installed AITM for one real delivery

## Outcome

One useful non-bootstrap story and its parent complete their first cycle in kburson/aitm. Installed commands produce the records. Independent reads confirm the same result on planning, GitHub and Project 24. A closed issue, configured guard list, manually set status or simulation cannot substitute. This enhancement supplies evidence to #1402. It does not automatically close or amend that epic.

## Five bounded outcomes

1. **Prepare history.** Use installed migration on disconnected copies of current planning and trunk. Account for every input, preserve legacy evidence and relationships and fence all 52 existing issuance reservations plus additions. Verify repeatable prediction, interruption recovery and byte-equivalent restoration. Deliver a reproducible reviewed candidate with no unresolved mandatory blocker. A dry-run summary alone fails.
2. **Permit only the intended operation.** Qualify the smallest supported route for native issuance, publication, closure and Project updates with a fresh, scoped writer and independent authenticated reader. The current terminal refuses real sends. Keep that default. Require explicit authorization for each exact subject, prior value, operation, signed intent, policy, actor and expiry. Rehearse the real path under network denial with durable claims, dropped replies, restart, stale and unauthorized refusals. Never resend an uncertain mutation.
3. **Activate only after both pass.** Require separate explicit owner authorization, fresh pins, verified backup and restore, drained writers, a repeated frozen inventory and a reviewed recovery procedure. Publish only at the expected tip. Verify the selected installation, store, policy, history, repository and Project independently before release. Stop on drift. Preserve both histories and recover forward after publication.
4. **Deliver the story.** Select and approve genuine work independent of this epic and its downstream wave before activation. Require live authority separately. Start its parent first. Use one reviewed manual PR with exact CI, current head XPR and verified landing. Verify delivery and independent readback.
5. **Deliver the parent.** Reject missing or stale child evidence. Recheck current child results and all required descendants. Complete the aggregate and produce the signed acceptance package, including costs, links and remaining limits.

For each subject require fourteen ordered passing results by identifier and phase plus separate mandatory terminal validation, authoritative publication receipts, current signed independent observations and no pending effects. Test incomplete close before irreversible effects and prove recovery on copies. Use GraphQL to manage Project 24. No operational shortcuts or fault injection in production. No fresh disposable platform, generic automation, repeat cycle or automated PR work.

## Limits

One through five are delivery obligations. Use disconnected rehearsals in place of a separate hosted pilot for this enhancement only. Respect inherited release restrictions pending any necessary explicit amendment. A safety property requiring unavailable hosted proof stops activation. At four active agent-hours per child or the first infeasible requirement, preserve the evidence and return the affected scope to the owner. A hold is never delivery. Keep discoveries as unprioritized independent requests with no dependency edges. No automatic budget extension.
TARGET END
Owner directed a new enhancement above #1402 implementing the five outcomes in the proposal. Direct Grok XPR before hydration. Keep scope minimal. Unrelated discoveries are unranked feature requests without dependencies. No standalone public pilot for this epic. Separate explicit activation and live subject authorization remain required. Planning intake 60cb7f1b87736909edbc979c43f82bb264b8efc0. Review this artifact only. For documents assess intent, feasibility gates and sufficiency without requiring execution.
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
def _check_store_identity(anchor: StoreAnchor, content: bytes | None) -> None:
    try:
        data = json_loads(content or b"", object_pairs_hook=_unique_coordinates)
    except ValueError as error:
        raise ValueError("Planning store metadata is missing or invalid.") from error
    if (
        not isinstance(data, dict)
        or data.get("schema") != "aitm.store/v1"
        or data.get("store_uuid") != anchor.store_uuid
        or data.get("root_commit", anchor.root_commit) != anchor.root_commit
    ):
        raise ValueError("Planning store metadata disagrees with the trusted anchor.")


def _check_installed_tip(installation: Installation, tip: str) -> None:
    repo = installation.repository
    path = ".aitm/store.json"
    _check_store_identity(
        installation.store, repo.read_blobs(repo.read_tree(tip).tree, (path,))[path]
    )

def _ready(
    operation_id: str,
    installation: Installation,
    policy: PolicySnapshot,
    published: bool,
    ports: ServicePorts,
) -> InitResult:
    from aitm_core.ext.discovery import run_provider_init, validate_mounted_registry
    from aitm_core.ext.registry import load_extensions

    _check_installed_tip(installation, installation.repository.tip().revision)
    registry = load_extensions(policy, ports.extension_declarations)
    validate_mounted_registry(registry)
    _record_installation(installation, policy.revision)
    ports, unavailable = _init_provider_ports(ports, policy.config.providers, registry)

    messages, pending = _readiness(installation, ports, policy.config)

    def drift_decisions(self, scope):
        self.require(scope, self.operation)
        return self.host.drift_decisions(scope)

    def require_pilot(self, scope):
        if (
            scope.repo == "kburson/aitm"
            or scope.project == PROJECT
            or self.host.isolated_pilot(scope) is not True
        ):
            raise Hold("live cutover disabled")

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        send = self.host.prepare_send(scope, delta)
        if not callable(send):
            raise Hold("unsupported conditional operation")

        def guarded(key):
            self.require(scope, self.operation)
            self.require_pilot(scope)
            return send(key)

        return guarded

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    def finish(self, scope, operation):
        self.require(scope, operation)

        def state():
            values = []
            for field in ("issue-closed", "board-terminal"):
                ob = self.observe(scope, Target(scope.repo, scope.story, field))
                if not ob.complete or not ob.version or type(ob.value) is not bool:
                    raise Hold("partial closure")
                values.append(ob.value)
            return values

        before = state()
        confirmed = self.host.confirmed(scope, operation)
        if type(confirmed) is not bool:
            raise Hold("unknown closure receipt")
        if not confirmed:
            self.require_pilot(scope)
            self.require(scope, operation)
            pending = self.host.pending(scope, operation)
            if type(pending) is not bool:
                raise Hold("unknown pending receipt")
            if pending:
                if self.host.probe(scope, operation) is not True:
                    raise Hold("pending closure requires scoped repair and readback")
            elif any(before):
                raise Hold("unexpected early closure. Reconcile before signoff")
            else:
                try:
                    self.host.advance(scope, operation)
                except TimeoutError:
                    if self.host.probe(scope, operation) is not True:
                        raise Hold("ambiguous closure") from None
        if self.host.confirmed(scope, operation) is not True or not all(state()):
            raise Hold("unconfirmed closure or status")
        return True
