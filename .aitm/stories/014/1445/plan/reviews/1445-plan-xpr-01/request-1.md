Formal direct XPR for kburson/aitm #1445, plan only, round 1. Independent reviewer Grok 4.7 High. Codex author and responder. Evaluate the complete target SHA-256 e551e166bf0a3c24fced03bc9d4ad309f12689afbc36e738bd3fcc81cd488ccb supplied below. No tools or delegation. Identify material correctness, scope or evidence issues. Decide independently. Return Markdown under 500 words with explicit ACCEPT or REVISE naming kind and digest, open finding IDs with actionable reasons or explicitly none. Accept only if all material findings resolved. Do not require actual implementation at document stage.
TARGET START
# #1445 implementation plan for review

Design SHA-256 1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80. Target trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97. The implementing Codex session owns closure. Count all active effort including reviews against four agent-hours. Log waits separately. Stop on ambiguity, unrelated mapping changes, insufficient budget or scope expansion. Preserve the first failing input, expected and actual result and evidence for owner decision.

1. **Before Develop.** Require independent declared-manual direct Grok 4.7 High XPR acceptance of the exact design and separately of this plan. Follow direct-review.md with user-selected installed harnesses and no legacy tool dependency. Record distinct review IDs, digests, verdicts and closed findings. Renew changed artifacts and update the plan binding if needed. Each review has its own 20 rounds, one initial attempt and at most one recovery. Recheck ownership, dependencies, scope, JIT, tips, planned CI and planning checklist. Run ordinary native delivery admission per docs/ci.md with current planning, retain observations and honor holds. Only after gates pass, isolate a #1445 branch in a new worktree from verified trunk.
2. **Red unit proof.** In packages/aitm-core/tests/unit use the MemoryReader pattern from test_c46_mapping.py. Independently source the ten exact lines from the design pin, verify their hashes and retain original line endings. Use blank preceding lines to preserve positions and minimal matching headers. No live Git or network in tests. Capture the existing ten required refusals against the new expectation. Assert one normalized event per reviewed occurrence, unchanged data, actor, timestamp, provenance including absent keys, identity, raw source digest and path/line order. Repeat with the same inputs.
3. **Negative controls.** Keep a valid envelope with malformed estimate, an unknown core type, changed provenance, an extra priority field, changed raw whitespace, a copied line at a different offset and a stale digest paired with altered parsed data. Require each unsupported occurrence to remain opaque with its own required blocker. A truly invalid envelope still fails validation. A duplicate at a new line cannot consume or duplicate the original match. Compare projected state, priority, kind, relationships and issuance against a control without these updates.
4. **Green implementation.** Restrict production edits to packages/aitm-core/src/aitm_core/migration/v0.py. Derive a private immutable set of reviewed occurrence tuples from the pin, independently checking each against the design. Include path, line, story, raw SHA-256 and whole-envelope SHA-256 over sorted compact JSON with ASCII escapes, UTF-8 encoding and nonfinite values rejected. Fail closed on serialization failure. Check file and envelope story affinity. Consult only for core.story.updated after _normalize and before opaque fallback. Reuse the existing known path once. Leave all other classification, inventory, apply, declarations and CLI behavior alone. Rerun isolated cases, adjacent mapping, migration and reservation coverage and applicable repository checks. No new integration suite.
5. **Disconnected comparison.** Build and install the candidate in isolation. Verify executable, interpreter, imported files and wheel hashes. Deny networking. Run the baseline command from baseline.md twice per tip on the candidate. Compare complete reports and separately compare map_v0 results from both builds on identical inputs. Only the ten reviewed events may move from opaque into ordered events and only their ten blockers may disappear. Compare remaining sequences, stories, links, parentage, aliases and every reservation tuple and predicate result, including the unreserved control. Verify exact source bytes from Git. Expect 9,798 mapped on the pin and 9,821 on the recorded refresh, three #1158 opaque, 52 issuance holds, zero cutover blockers and zero remote effects on each. Refresh planning again and establish a same-tip baseline if advanced. Keep prediction unavailable on undeclared runs. Stop on drift outside this delta. Never apply or cut over.
6. **Delivery.** Retain red and green proof, digests, timings, effects and scope in planning. Open a dedicated PR into trunk without automatic closure. Follow the manual checklist through Test and Review. Validate authenticated CI and trusted verification on the actual candidate and base, independent SAR and other required reviews, plus a separate formal Grok 4.7 High XPR accepting that exact PR head. Resolve findings and renew affected gates after drift. Merge only after verified clearance. Verify landing, signed retrospective, linked PR, Agent Cost table with unknowns where needed, Project and issue reconciliation, native follow-up where applicable and safe branch/worktree housekeeping. Close only #1445. Retain evidence on failure.
TARGET END
Design reference
# #1445 design for review · Preserve ten historical updates

The v0 importer should recognize ten manual bookkeeping entries as evidence. A successful match means only that the importer can account for that historical line. It gives no authority to change state, start a clock, issue an identity, update a link, estimate or rank, or open a referenced file.

## Boundary and evidence

On trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97, inventory_v0 reads exact Git blobs and hashes each nonblank line including its terminator. In packages/aitm-core/src/aitm_core/migration/v0.py, _normalize accepts these envelopes and preserves origin and provenance. map_v0 then diverts every unrecognized core type to opaque evidence with a required cutover blocker. The first failure is #1238 line 3. Keep this default.

Use planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 as the sole source for the reviewed set. Each path is .aitm/stories/<three-digit thousands bucket>/<story>/events.jsonl. The following SHA-256 values bind the complete original line, including narrative text, actor, timestamp and nested values.

| Story | Line | Meaning | Raw SHA-256 |
|---|---:|---|---|
| 1238 | 3 | SDK scope | e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5 |
| 1402 | 16 | Coordination checkpoint | 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0 |
| 1438 | 3 | CLI scope | bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d |
| 1439 | 3 | Prerequisite and attachment revision | 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3 |
| 1440 | 3 | Rank from null | e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a |
| 1440 | 11 | Estimate and revision | 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72 |
| 1441 | 3 | Rank from null | 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f |
| 1441 | 8 | Estimate and revision | ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0 |
| 1442 | 3 | Rank from null | d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a |
| 1442 | 8 | Estimate and revision | 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851 |

All ten use v0, core.story.updated, a Codex agent, manual-bootstrap and runtime_transition false. The estimate entries on #1440 and #1441 omit implementation_clock. The other eight carry false. Preserve absence exactly. #1439 describes two attachments and #1438 as a prerequisite. No dependency operation follows. The #1402 checkpoint explicitly retains Dev.

## Decision

Keep the generic type set unchanged. At the classification boundary after normal validation, use a pure predicate of the inventory record for this one type. Require the reviewed path, physical line, matching file and envelope story, raw digest and complete parsed envelope. Bind parsed content independently with a second fingerprint derived from that same pinned line using sorted compact JSON in UTF-8 with ASCII escaping and no nonfinite numbers. This prevents a stale origin attached to modified in-memory data from passing. Derive constants offline during implementation. No runtime Git lookup, user override, current-tip equality or external manifest. Exact occurrences survive unrelated appends. Reformatting, relocation or a new occurrence requires fresh consideration.

On match use the existing known-event path once, retaining the normalized event, path-line-digest identity and path/line ordering. Preserve the original bytes in the immutable source blob, never reconstruct them from JSON. On mismatch retain the same opaque record and required blocker. Earlier invalid input continues to fail at its existing validation boundary. No special case for declarations. No new command, schema, writer or apply operation.

The mapper also feeds migration preview and apply. Keep all independent gates intact. In particular, generic priority inference can read data from any mapped event. None of these ten contains priority. State and issuance depend on other event types. Prove unchanged projections, aliases, links and reservations by comparison, including against refreshed planning. Stop on any unrelated difference or uncertain interpretation.

## Acceptance

On the pin, move exactly ten of 9,801 records from opaque to mapped, yielding 9,798 mapped and only the three #1158 witnesses opaque. Remove only the corresponding ten cutover blockers. Keep all 52 unresolved issuance findings and their reserved keys. Repeat deterministically, refuse malformed and unknown required inputs, and demonstrate zero remote effects. Prediction availability is a separate observation. No migration, historical correction, adoption credit or further story is authorized.
Story at intake
---
schema: "aitm.story/v0"
id: 1445
title: "[Defect] Import the ten blocked legacy story updates without losing evidence"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1445"
parent: null
rank: 100
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:39Z"
updated: "2026-12-25T03:32:57Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Defect] Import the ten blocked legacy story updates without losing evidence

Blocks #1402 · P0 · Rank 100 · M · Estimate 3 agent-hours

## Failure

The installed v0 dry run at planning `1ceffa1bd` rejects ten `core.story.updated` records on #1238, #1402, #1438–#1442. This prevents cutover prediction. Six are cleanup rank and estimate updates.

## Smallest deliverable

Given the ten pinned inputs, classify only reviewed payloads and provenance. Preserve raw bytes, order and provenance. Map each once during dry run without granting a lifecycle transition or issuing an identity.

## Independent acceptance

Exercise all ten, one malformed variant and an unknown required type. Both invalid cases must still block. Repeated mapping must agree. Compare the full dry run against the baseline. Clear exactly these ten blockers, retain the three #1158 opaque records and preserve all 52 issuance reservations. On the pinned input expect 9,798 mapped events and three opaque records. Zero remote effects.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop on ambiguous meaning or any unrelated mapping change. No historical edits, blanket allowlist, declaration override or migration apply. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [ ] Grok XPR accepted the exact story design.
- [ ] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Backlog publication only. No live execution or cutover authority.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
Owner authorized execution using direct formal review as follows
# Direct review sessions · adopted 25 December 2026

Owner decision for #1445. Direct formal sessions replace the old tool requirement. This supersedes the broker recovery prerequisite in the earlier review notes for this work. No registration, installation of the legacy tool, activation, hook or broker receipt is required. Keep all independent delivery gates and prior records.

A user selects a type, installed harness, model and effort for each role, including a responding collaborator when needed, and directs AITM to connect. The procedure is independent of harness or provider. Adapter choices are deferred. No automatic connection is claimed in this manual pilot. The named reviewer in this story is a user selection. Preserve all nonsecret session collateral here on planning. Use session aliases instead of raw runtime identifiers. Keep provider transport metadata private. No confidential review content may be omitted silently.
## Session selection

Before requesting review, show the effective choices and their source. Reuse explicit owner selections. Ask only for missing choices that affect the outcome. Record type, owning story, subject, purpose, exact revision, requested provider, model and effort per participant, and who owns each role. Allow a user to reverse the roles before launch. A coordinator may assemble evidence but cannot issue a reviewer's verdict. If an existing author session cannot change models, select an appropriately configured collaborator or stop. Never silently substitute a model or effort. Record reported settings separately from requested settings and flag any gap.

| Type | Participants |
|---|---|
| SAR | One selected worker from the author's provider family performs self-assessment. No independent approval credit. |
| SPR | Author or responding collaborator and reviewer in distinct sessions of the same provider family. |
| XPR | Author or responding collaborator and reviewer in distinct sessions and provider families. Check independence against the actual author and all implementers, even when another agent handles responses. |

In a pair, designate the reviewer who inspects and decides and the responder who evaluates findings, edits within scope and returns evidence. Track additional advisers separately. If a reviewer becomes an implementer, obtain fresh independent review. A supplemental session cannot replace a mandated level or named reviewer. For #1445 use Grok 4.7 High as reviewer in separate design, plan and PR-head XPR sessions. The two document verdicts precede implementation.

## Planning record

Use .aitm/stories/<bucket>/<owner-id>/<kind>/reviews/<session-key>/ on planning. Use design or plan for documents and source for code. Include the owner ID, kind, level, UTC start and a unique suffix in the key. For example, the #1445 design path begins .aitm/stories/014/1445/design/reviews/1445-design-xpr-. Record the owning story in every manifest, even if the artifact lives elsewhere. Link each session from the story checklist and review index. Keep an explicit predecessor reference on a replacement.

- Save the selection, roles, session aliases, scope, acceptance criteria, instructions, exact request and input packet with attachments, original path, base commit, content digests and timestamps. For code capture repository, PR, base, head, tree, reviewed diff and verification evidence.
- Keep every round's original publishable reviewer response, finding IDs, author response, disposition, changed bytes or reproducible patch, new digest, reviewer decision, model and effort observations, timing and costs. Mark unavailable values unknown. Record failed launches, interruptions, recovery, rejected and superseded attempts.
- Keep document import files together using the existing portable manifest, numbered patches starting at 000 and paired reviewer and author responses starting at 1. Use the source-review schema for code. Keep supplementary collateral beside the import bundle. Verify replay and identity mapping before claiming Core validation. Manual evidence carries declared-manual assurance only.
- Checkpoint each round on planning. Verify the committed inventory and hashes by readback. Keep prior rounds intact. Link the final evidence commit from the checklist. Never count a local scratch folder as durable delivery.

## Public repository handling

Prepare publishable inputs before dispatch. Never commit credentials, authentication material, raw provider session identifiers or private transcripts in plaintext. Use stable aliases and preserve required confidential originals in an encrypted attachment in the session folder only with approved recipients and verified recovery. Never store keys there. If safe retention is unavailable, keep originals private and mark publication incomplete. Do not claim a redacted copy is the original.

## Decision and recovery

Only the designated reviewer can explicitly accept the exact final revision after all findings are accounted for and closed. Keep the decision and its original evidence together. Require independent checks for stale revisions, role conflicts and missing rounds. Preserve applicable CI, SAR, verification and merge requirements. A change invalidates acceptance for that artifact. Each review has 20 rounds, one initial attempt and at most one recovery. After interruption verify the last completed exchange before sending again. An unknown outcome stays unresolved. An accepted review closes. A newly opened review has its own allowance.

Supersede the legacy tool requirement for covered sessions. No peer-review installation, registration, activation, broker, hooks, native receipt or invocation is required. Preserve prior evidence and existing registrations. Do not convert prior advisory conversations into formal credit. Validate the first direct session against the actual evidence rules before claiming the process works end to end.
Pinned baseline and refreshed observations
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 824 9801 9788 13 Counter({('unresolved-plan-entry-source', 'issuance'): 52, ('unsupported-required-legacy-event', 'cutover'): 10})
.aitm/stories/011/1158/events.jsonl 1 manual-planning 6c808f50a8d416854fd411be98293e06d3c4ac95b71307d2bc14aa42f5d74106
.aitm/stories/011/1158/events.jsonl 2 manual-planning a5e7305fa8ffdd2e7379168f51a4ae86c5cbd30dc01d2b4ecc6dad83b0413f95
.aitm/stories/011/1158/events.jsonl 3 manual-checkpoint a5aefede508d69c45618cf58186e64932abde3c1acf8e0120bbb6e3aeef67424
.aitm/stories/012/1238/events.jsonl 3 core.story.updated e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5
.aitm/stories/014/1402/events.jsonl 16 core.story.updated 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0
.aitm/stories/014/1438/events.jsonl 3 core.story.updated bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d
.aitm/stories/014/1439/events.jsonl 3 core.story.updated 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3
.aitm/stories/014/1440/events.jsonl 3 core.story.updated e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a
.aitm/stories/014/1440/events.jsonl 11 core.story.updated 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72
.aitm/stories/014/1441/events.jsonl 3 core.story.updated 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f
.aitm/stories/014/1441/events.jsonl 8 core.story.updated ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0
.aitm/stories/014/1442/events.jsonl 3 core.story.updated d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a
.aitm/stories/014/1442/events.jsonl 8 core.story.updated 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851
52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd False
2af5e83ba22aa8a71fa0b38cc234918b603f328b 829 9824 9811 13 Counter({('unresolved-plan-entry-source', 'issuance'): 52, ('unsupported-required-legacy-event', 'cutover'): 10})
.aitm/stories/011/1158/events.jsonl 1 manual-planning 6c808f50a8d416854fd411be98293e06d3c4ac95b71307d2bc14aa42f5d74106
.aitm/stories/011/1158/events.jsonl 2 manual-planning a5e7305fa8ffdd2e7379168f51a4ae86c5cbd30dc01d2b4ecc6dad83b0413f95
.aitm/stories/011/1158/events.jsonl 3 manual-checkpoint a5aefede508d69c45618cf58186e64932abde3c1acf8e0120bbb6e3aeef67424
.aitm/stories/012/1238/events.jsonl 3 core.story.updated e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5
.aitm/stories/014/1402/events.jsonl 16 core.story.updated 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0
.aitm/stories/014/1438/events.jsonl 3 core.story.updated bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d
.aitm/stories/014/1439/events.jsonl 3 core.story.updated 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3
.aitm/stories/014/1440/events.jsonl 3 core.story.updated e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a
.aitm/stories/014/1440/events.jsonl 11 core.story.updated 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72
.aitm/stories/014/1441/events.jsonl 3 core.story.updated 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f
.aitm/stories/014/1441/events.jsonl 8 core.story.updated ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0
.aitm/stories/014/1442/events.jsonl 3 core.story.updated d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a
.aitm/stories/014/1442/events.jsonl 8 core.story.updated 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851
52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd False
Relevant implementation at 4637c7bc4823aa4efb53e85f288c3e26159f8a97
def _actor(value: JsonValue) -> EventActor | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("unresolved legacy actor")
    actor_kind = value.get("kind")
    if actor_kind not in ("agent", "human", "tool"):
        raise ValueError("unresolved legacy actor kind")
    preferred = _text(value.get("on_behalf_of"))
    alternate = _text(value.get("on-behalf-of"))
    if preferred is not None and alternate is not None and preferred != alternate:
        raise ValueError("conflicting legacy actor aliases")
    return EventActor(
        kind=actor_kind,
        harness=_text(value.get("harness")),
        session=_text(value.get("session")),
        on_behalf_of=preferred or alternate,
    )


def _normalize(record: LegacyRecord) -> MappedLegacyEvent:
    row = record.envelope
    event_type = _text(row.get("type", row.get("event")))
    if (
        event_type in ("manual-planning", "manual-checkpoint")
        and set(row)
        <= {"type", "issue", "from", "to", "at", "parent", "rank", "owner", "evidence"}
        and _id(row.get("issue")) is not None
        and all(_text(row.get(k)) for k in ("from", "to", "at", "evidence"))
    ):
        # Preserve the whole witness as opaque evidence. Never synthesize a transition.
        row = {"v": 0, "story": row["issue"], "ts": row["at"], "data": row}
    timestamp = _text(row.get("ts"))
    data = row.get("data")
    if type(row.get("v")) is not int or row["v"] != 0:
        raise ValueError("unsupported legacy version")
    if event_type is None or timestamp is None or not isinstance(data, dict):
        raise ValueError("unresolved legacy envelope")
    if datetime.fromisoformat(timestamp).utcoffset() is None:
        raise ValueError("legacy occurrence has no time zone")
    source_story = row.get("story")
    story = _id(source_story)
    if story != record.file_story and not (
        source_story is None and event_type.startswith("core.draft.")
    ):
        raise ValueError("unresolved legacy story affinity")

    if (
        event_type.startswith("core.estimate.")
        and data.get("phase") == "parent-plan-decomposition"
    ):
        data = {**data, "phase": "decomposition"}
    if event_type == "core.children.reconciled":
        children = data.get("children")
        if (
            set(data) != {"basis", "children"}
            or not _text(data["basis"])
            or not isinstance(children, list)
            or any(_id(child) is None or child == story for child in children)
            or len(set(children)) != len(children)
        ):
            raise ValueError("invalid child membership snapshot")
    if event_type == "core.children.added" and (
        not isinstance(data.get("children"), list) or not data["children"]
    ):
        raise ValueError("unresolved child membership")
    if event_type == "core.story.graduated":
        raw_origin = _text(data.get("origin_kind"))
        plan_key = _text(data.get("plan_key"))
        if (
            raw_origin
            in {
                "accepted-parent-decomposition",
                "parent-plan",
                "plan-entry",
                "parent-plan-decomposition",
            }
            and plan_key
        ):
            data = {**data, "source_kind": "plan-entry", "plan_key": plan_key}

    identity = _text(row.get("id"))
    if identity is None:
        origin = record.origin
        identity = f"{origin.path}:{origin.line}:{origin.raw_digest}"
    return MappedLegacyEvent(
        identity=identity,
        story=story,
        event_type=event_type,
        occurred_at=timestamp,
        actor=_actor(row.get("actor")),
        origin=record.origin,
        data=data,
        provenance=row.get("provenance"),
    )


def _event_blocker(event: MappedLegacyEvent, code: str) -> MigrationBlocker:
    return MigrationBlocker(
        _text(event.data.get("state", event.data.get("to")))
        for event in events
        if event.event_type in {"core.state.entered", "core.lifecycle.transitioned"}
    ]
    last_worktree = _text(fields.get("last-worktree"))
    worktree_id = None
    if last_worktree and (
        PurePosixPath(last_worktree).is_absolute()
        or PureWindowsPath(last_worktree).is_absolute()
    ):
        worktree_id = sha256(
            f"legacy-worktree-v0\0{last_worktree}".encode()
        ).hexdigest()
    priority = next(
        (
            value
            for event in reversed(events)
            if (value := _text(event.data.get("priority")))
        ),
        _text(fields.get("priority")),
    )
    return MappedLegacyStory(
        story=header.story,
        kind=kind,
        current_kind=current_kind,
        state=next(
            (state for state in reversed(states) if state), _text(fields.get("state"))
        ),
        priority=priority,
        plan_origin=fields.get("plan-origin"),
def map_v0(inventory: MigrationInventory) -> MappedRecords:
    """Project known data and report every unsupported required input."""
    blockers = list(inventory.blockers)
    known = []
    opaque = []
    by_story: dict[int, list[MappedLegacyEvent]] = defaultdict(list)
    headers: dict[int, list[LegacyHeader]] = defaultdict(list)
    for header in inventory.headers:
        headers[header.story].append(header)
    for record in inventory.records:
        try:
            event = _normalize(record)
        except ValueError:
            blockers.append(
                MigrationBlocker(
                    code="unresolved-legacy-envelope",
                    path=record.origin.path,
                    line=record.origin.line,
                    story=record.file_story,
                )
            )
            continue
        if event.event_type not in _RECORDED_CORE_TYPES:
            opaque.append(event)
            if event.event_type.startswith("core."):
                blockers.append(
                    _event_blocker(event, "unsupported-required-legacy-event")
                )
            continue
        known.append(event)

    # The original order is meaningful even when a legacy record is backdated.
    known.sort(key=lambda event: (event.origin.path, event.origin.line))
    opaque.sort(key=lambda event: (event.origin.path, event.origin.line))
    for event in known:
        if event.story is not None:
            by_story[event.story].append(event)
    for story in sorted(by_story.keys() - headers.keys()):
        blockers.append(_event_blocker(by_story[story][0], "missing-legacy-header"))

    stories = []
    selected_headers = []
    for story, candidates in sorted(headers.items()):
        header = candidates[0]
        parent = PurePosixPath(header.path).parent
        if len(candidates) > 1 or any(
            PurePosixPath(event.origin.path).parent != parent
            for event in by_story[story]
        ):
            blockers.append(
                MigrationBlocker(
                    code="ambiguous-legacy-story-path", path=header.path, story=story
                )
            )
            continue
        stories.append(_map_story(header, by_story[story], blockers))
        if _id(header.fields.get("id")) == story:
            selected_headers.append(header)
    dependencies = _links(known, selected_headers, blockers)
    parentage = _parentage(known, selected_headers, blockers)
    issuance_aliases = _issuance_aliases(known, inventory, blockers)
    return MappedRecords(
        stories=tuple(stories),
        events=tuple(known),
        dependencies=dependencies,
        parentage=parentage,
        issuance_aliases=issuance_aliases,
        opaque=tuple(opaque),
        blockers=tuple(blockers),
    )


def entry_reserved(mapped: MappedRecords, parent: int, key: str) -> bool:
    """Historic issue identities cannot be reissued as fresh plan entries."""
    for event in mapped.events:
        if (
            event.event_type != "core.story.graduated"
            or event.data.get("source_kind") != "plan-entry"
        ):
            continue
        observed = _text(event.data.get("plan_key"))
        if observed is not None and observed != key:
            continue
        path = _text(event.data.get("from"))
        owner = _PLAN_PATH.fullmatch(path) if path else None
        # Unknown ownership blocks the same key everywhere, never an inferred alias.
        if owner is None or int(owner[1]) == parent:
            return True
    return False
