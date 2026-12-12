"""Admit native timing using the original close and independent producer custody."""

from argparse import ArgumentParser
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads
from pathlib import Path, PurePosixPath
from uuid import UUID

from aitm_core.cli.delivery_source import read_hosted_close
from aitm_core.delivery.dispatch_ledger import DispatchHold, DispatchLedger
from aitm_core.delivery.hosted_receipt import HostedRunEvidence
from aitm_core.models.operations import story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.signoff import _close_path
from aitm_core.store.objects import GitCommandError, Repository
from aitm_usage.effort.delivery_capture import (
    DeliveryRecorder,
    DeliveryScope,
    verify_bundle,
)
from aitm_usage.effort.delivery_publication import (
    _artifact_path,
    publish_delivery_qualification,
)
from delivery_pilot import REPOSITORY, pilot_claim
from delivery_pilot_evidence import read_pilot_evidence
from delivery_pilot_qualification import _assignment, _native_lineage, _one, _require
from verify_pr import EvidenceGitHub

from tools.story_dashboard.delivery import (
    CloseKey,
    DeliveryMeasure,
    VerifiedCycle,
    Work,
    project_delivery,
)

_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
_PILOT = (
    "023f2bec-403c-4059-b0e2-fb46ba1d0882",
    "d6ce45ef-6ed5-4b5f-8222-be7fa5be1583",
)


def _ms(value: str | datetime) -> int:
    stamp = datetime.fromisoformat(value) if isinstance(value, str) else value
    return (stamp - _EPOCH) // (datetime.resolution * 1000)


def _pauses(rows):
    pending = {}
    blocked = {}
    observed = []
    for row in rows:
        kind, identity, at, facts = row["kind"], row["id"], row["utc_ms"], row["facts"]
        if kind in {"block", "decision"}:
            _require(identity.endswith(":forward"), "Unsupervised user boundary.")
            pending[identity] = (kind, facts["request"])
        elif kind in {"block-observed", "decision-observed"}:
            intent, request = facts["intent"], facts["request"]
            _require(
                identity == intent + ":observed"
                and pending.pop(intent, None)
                == (kind.removesuffix("-observed"), request),
                "Unmatched observed user boundary.",
            )
            if kind == "block-observed":
                blocked[request] = at
            else:
                _require(request in blocked, "Unmatched observed unblock.")
                observed.append((blocked.pop(request), at))
    _require(not blocked and not pending, "Unresolved user request.")
    return tuple(observed)


def _work(rows, dispatch, basis):
    starts = {
        row["facts"]["operation"]: row for row in rows if row["kind"] == "work-start"
    }
    closes = {
        row["facts"]["operation"]: row for row in rows if row["kind"] == "work-end"
    }
    _require(starts.keys() == closes.keys(), "Incomplete supervised work.")
    evidence = basis.receipt.evidence
    send = basis.receipt.sent
    for operation, start in starts.items():
        end = closes[operation]
        role = start["facts"]["role"]
        begin, finish = start["utc_ms"], end["utc_ms"]
        if role == "ci":
            _require(
                operation == dispatch.operation
                and start["facts"]["source"] == operation
                and start["assignment"]
                == _assignment(dispatch.assignment, dispatch.generation)
                and (end["facts"]["outcome"], end["facts"]["exit_code"])
                == ("exited", 0)
                and begin
                <= _ms(send.sent_at)
                <= _ms(evidence.started_at)
                <= _ms(evidence.job.completed_at)
                <= finish,
                "Managed CI differs from the authenticated hosted run.",
            )
            yield Work(
                operation, role, (_ms(send.sent_at), _ms(evidence.job.completed_at))
            )
            continue
        _require(
            start["id"] == operation + ":start" and end["id"] == operation + ":end",
            "Work interval lacks a supervised process.",
        )
        if role == "review":
            _require(
                operation == basis.review_id
                and start["facts"]["source"] == dispatch.commit
                and (end["facts"]["outcome"], end["facts"]["exit_code"])
                == ("exited", 0),
                "Reviewer process differs from the accepted native review.",
            )
        yield Work(operation, role, (begin, finish))
    _require(
        dispatch.operation in starts
        and starts[dispatch.operation]["facts"]["role"] == "ci"
        and basis.review_id in starts
        and starts[basis.review_id]["facts"]["role"] == "review",
        "The authenticated CI operation or accepted reviewer is absent.",
    )


def _observed_cycle(basis, rows, checkpoint, cutoff, bundle):
    receipt, inventory = basis.receipt, basis.inventory
    dispatch = receipt.sent.claim.scope
    terminal = inventory.terminal
    first = inventory.cycle_first_sequence
    boundaries = [event for event in inventory.boundaries if event.sequence >= first]
    pickup = _one(
        (event for event in boundaries if event.phase == "pickup"),
        "Missing native pickup.",
    )
    done = _one(
        (
            event
            for event in boundaries
            if event.event == terminal.event and event.phase == "done"
        ),
        "Missing native Done.",
    )
    _require(
        first > 0
        and not inventory.missing
        and _ms(pickup.timestamp) <= _ms(done.timestamp) <= _ms(cutoff)
        and basis.close.attempt == dispatch.attempt
        and basis.close.generation == dispatch.generation
        and basis.close.policy == inventory.policy == dispatch.policy
        and basis.workflow == dispatch.core_workflow
        and basis.store == dispatch.store
        and terminal.delivery_proof_digest == basis.close.delivery_digest
        and rows[0]["id"] == basis.enrollment.operation == dispatch.operation
        and rows[-1]["facts"]["source"] == done.event
        and rows[-1]["utc_ms"] >= _ms(done.timestamp),
        "Native and managed delivery coordinates disagree.",
    )
    lineage, rebounds = _native_lineage(
        boundaries, dispatch.attempt, pickup, dispatch, require_transfer=False
    )
    spans = inventory.parking_intervals
    _require(
        {span.phase for span in spans} == {"backlog", "ready"}
        and all(span.exit is not None for span in spans),
        "Native parking coverage is incomplete.",
    )
    marks = [row for row in rows if row["kind"] == "phase"]
    _require(
        {(row["facts"]["phase"], row["facts"]["source"]) for row in marks}
        <= {
            (entry.phase if entry.phase != "pickup" else "active", entry.event)
            for entry in boundaries
            if entry.phase in {"backlog", "ready", "pickup"}
        }
        and any(
            row["facts"] == {"phase": "active", "source": pickup.event}
            and row["utc_ms"] >= _ms(pickup.timestamp)
            for row in marks
        )
        and all(
            any(
                row["facts"] == {"phase": "ready", "source": span.entry.event}
                and row["utc_ms"] >= _ms(span.entry.timestamp)
                for row in marks
            )
            for span in spans
            if span.phase == "ready"
        ),
        "Managed phase sources differ from native parking and pickup.",
    )
    transfers = [row for row in rows if row["kind"] == "transfer"]
    _require(
        rows[0]["assignment"] == _assignment(lineage[0].binding, lineage[0].generation)
        and len(transfers) == len(rebounds)
        and all(
            (row["assignment"], row["facts"]["successor"])
            == (
                _assignment(native.prior_binding, native.prior_generation),
                _assignment(native.binding, native.generation),
            )
            and row["utc_ms"] >= _ms(native.timestamp)
            for row, native in zip(transfers, rebounds, strict=True)
        ),
        "Managed holder changes differ from the native lineage.",
    )
    end = _ms(done.timestamp)
    work = tuple(_work(rows, dispatch, basis))
    pauses = _pauses(rows)
    _require(
        all(item.span[1] <= end for item in work)
        and all(stop <= end for _, stop in pauses),
        "Work or a user pause extends beyond authoritative Done.",
    )
    return VerifiedCycle(
        CloseKey(dispatch.project, dispatch.story, terminal.operation),
        dispatch.cycle,
        pickup=_ms(pickup.timestamp),
        done=end,
        parking=tuple(
            (span.phase, (_ms(span.entry.timestamp), _ms(span.exit.timestamp)))
            for span in spans
        ),
        pauses=pauses,
        work=work,
        evidence=(
            basis.origin,
            terminal.close_receipt_digest,
            terminal.delivery_proof_digest,
            checkpoint["digest"],
            sha256(bundle).hexdigest(),
            receipt.digest,
        ),
    )


def _receipt_data(basis, scope, cycle, bundle, checkpoint, expected):
    terminal = basis.inventory.terminal
    return {
        "schema": "aitm.delivery-source-qualification/v1",
        "scope": scope.wire(),
        "store": basis.store,
        "expected_head": expected,
        "native": {
            "close_commit": basis.origin,
            "close_receipt_sha256": terminal.close_receipt_digest,
            "delivery_proof_sha256": terminal.delivery_proof_digest,
            "journal_sha256": basis.inventory.journal_sha256,
        },
        "provider": {"receipt_sha256": basis.receipt.digest},
        "delivery": project_delivery({cycle.key: (cycle,)}, {scope.story: cycle.key})[
            scope.story
        ].wire(),
        "coverage": {
            "checkpoint": checkpoint,
            "bundle_sha256": sha256(bundle).hexdigest(),
            "done": terminal.event,
        },
    }


def _verify_publication(basis, scope, cycle, bundle, checkpoint, *, publish):
    installation = basis.installation
    repo = installation.repository
    checked = preflight_policy(installation)
    shared = checked.views.shared
    _require(
        shared is not None and shared.status == "verified",
        "Shared planning is unverified.",
    )
    tip = repo.read_tree(shared.valid_tip)
    bundle_path = _artifact_path(scope)
    path = bundle_path.removesuffix(".json") + "-qualification.json"
    files = repo.read_blobs(tip.tree, (bundle_path, path))
    raw = files[path]
    is_pilot = (str(scope.project), str(scope.cycle)) == _PILOT
    if raw is None and publish and not is_pilot:
        result = project_delivery({cycle.key: (cycle,)}, {scope.story: cycle.key})[
            scope.story
        ]
        _require(result.coverage == "complete", "Incomplete timing cannot be admitted.")
        receipt = _receipt_data(basis, scope, cycle, bundle, checkpoint, tip.revision)
        publish_delivery_qualification(
            scope,
            repo.root,
            installation.store.planning_remote,
            expected_head=tip.revision,
            terminal_commit=basis.origin,
            source_blobs=basis.source_blobs,
            bundle=bundle,
            qualification=dumps(
                receipt, sort_keys=True, separators=(",", ":")
            ).encode(),
        )
        return _verify_publication(
            basis, scope, cycle, bundle, checkpoint, publish=False
        )
    _require(
        raw is not None
        and files[bundle_path] == bundle
        and all(repo.has_regular_blob(tip.tree, item) for item in (path, bundle_path)),
        "Original paired qualification publication is missing.",
    )
    receipt = loads(raw)
    required = _receipt_data(
        basis, scope, cycle, bundle, checkpoint, receipt["expected_head"]
    )
    origin = repo.record_origin(tip, path)
    _require(
        repo.parent(origin) == required["expected_head"]
        and repo.is_ancestor(basis.origin, required["expected_head"]) is True
        and repo.read_blobs(origin.tree, (path, bundle_path)) == files,
        "Qualification publication does not retain both exact artifacts.",
    )
    if is_pilot:
        _require(
            receipt["schema"] == "aitm.delivery-pilot-qualification/v1"
            and receipt["tracking_issue"] == 1148,
            "The pilot qualification identity differs.",
        )
        for section in ("native", "provider", "coverage"):
            _require(
                all(receipt[section].get(k) == v for k, v in required[section].items()),
                "Pilot qualification differs from the independent source.",
            )
        _require(
            receipt["store"] == basis.store and receipt["scope"] == scope.wire(),
            "Pilot scope differs.",
        )
    else:
        _require(
            receipt == required,
            "Published admission differs from the independent source.",
        )
    return origin.revision


def _read_cycle(basis, cutoff, observe, *, publish=False):
    sent = basis.receipt.sent
    dispatch = sent.claim.scope
    scope = DeliveryScope(UUID(dispatch.project), dispatch.story, UUID(dispatch.cycle))
    ledger = DispatchLedger(state_directory(basis.installation.repository))
    recorder = DeliveryRecorder(ledger.producer_database(basis.enrollment.operation))
    checkpoint = recorder.checkpoint(scope)
    bundle = recorder.bundle(scope)
    rows = verify_bundle(bundle, checkpoint)
    observed = observe(
        dispatch,
        ledger.recover(sent.claim),
        sent.sent_at,
        ledger.acknowledged(sent.claim, sent.send_id),
    )
    if observed != basis.receipt.evidence:
        raise DispatchHold("Re-observed provider result differs from native delivery.")
    cycle = _observed_cycle(basis, rows, checkpoint, cutoff, bundle)
    origin = _verify_publication(
        basis, scope, cycle, bundle, checkpoint, publish=publish
    )
    return replace(cycle, evidence=(*cycle.evidence, origin))


def read_verified_cycles(
    installation,
    story: int,
    cutoff: datetime,
    *,
    observe,
    publish=False,
    requested=None,
) -> tuple[VerifiedCycle, ...]:
    """Read the current close and its original signed predecessor cycles."""
    selected = preflight_policy(installation).views.shared
    _require(
        selected is not None and selected.status == "verified",
        "Planning is unverified.",
    )
    repo = installation.repository
    current = repo.read_tree(requested or selected.valid_tip)
    basis = read_hosted_close(
        story, installation=installation, requested=current.revision
    )
    cycles = []
    for event in basis.inventory.boundaries:
        if (
            event.phase != "done"
            or event.sequence >= basis.inventory.cycle_first_sequence
        ):
            continue
        origin = repo.record_origin(current, _close_path(story, event.operation))
        earlier = read_hosted_close(
            story, installation=installation, requested=origin.revision
        )
        cycles.append(_read_cycle(earlier, cutoff, observe))
    cycles.append(_read_cycle(basis, cutoff, observe, publish=publish))
    return tuple(cycles)


def github_observer():
    github = EvidenceGitHub(REPOSITORY)

    def observe(scope, value, sent_at, run):
        return HostedRunEvidence.model_validate(
            read_pilot_evidence(
                github,
                pilot_claim(scope),
                value,
                sent_at=sent_at,
                acknowledged_run_id=run,
            )
        )

    return observe


def read_dashboard_delivery(root, tree):
    """Select only production timing from the same installed planning tree."""
    installation, _ = _active_installation(
        Repository(root, "refs/heads/aitm-delivery-actual")
    )
    checked = preflight_policy(installation)
    shared = checked.views.shared
    _require(
        shared is not None
        and shared.status == "verified"
        and shared.valid_tip == tree.commit,
        "Dashboard planning pin does not match the installed verified shared tip.",
    )
    _require(
        installation.store.store_uuid != _PILOT[0],
        "The disposable pilot is not a production dashboard.",
    )
    observe = github_observer()
    records = {}
    selected = {}
    holds = {}
    for number, story in tree.stories.items():
        if story.state != "done":
            continue
        evidence = (
            str(
                PurePosixPath(story_event_path(number)).parent
                / "evidence"
                / "hosted-enrollment"
            )
            + "/"
        )
        if not any(path.startswith(evidence) for path in tree._blobs):
            continue
        try:
            cycles = read_verified_cycles(
                installation, number, tree.as_of, observe=observe, requested=tree.commit
            )
            key = cycles[-1].key
            _require(key.project != _PILOT[0] and key.story == number, "Foreign scope.")
        except (ValueError, GitCommandError, OSError, KeyError):
            holds[number] = DeliveryMeasure(reasons=("native-delivery-evidence-held",))
            continue
        records[key] = cycles
        selected[number] = key
    return project_delivery(records, selected) | holds


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("story", type=int)
    parser.add_argument(
        "--pilot", action="store_true", help="Show only the isolated #1148 witness."
    )
    parser.add_argument(
        "--publish", action="store_true", help="Publish qualified native inputs."
    )
    options = parser.parse_args()
    try:
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-delivery-actual")
        )
        _require(
            not (options.pilot and options.publish), "Pilot receipts are read-only."
        )
        cycles = read_verified_cycles(
            installation,
            options.story,
            datetime.now(UTC),
            observe=github_observer(),
            publish=options.publish,
        )
        key = cycles[-1].key
        pilot = (key.project, cycles[-1].cycle) == _PILOT
        _require(
            options.pilot == pilot, "The disposable pilot must be requested explicitly."
        )
        print(
            dumps(
                {
                    "scope": {
                        "project": key.project,
                        "story": key.story,
                        "cycle": cycles[-1].cycle,
                    },
                    "pilot": pilot,
                    "delivery": project_delivery({key: cycles}, {key.story: key})[
                        key.story
                    ].wire(),
                },
                sort_keys=True,
            )
        )
    except (OSError, ValueError, GitCommandError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
