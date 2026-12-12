"""Operate the enrolled #1148 pilot through the installed Core authority."""

import argparse
from json import dumps
from pathlib import Path

from delivery_pilot_evidence import (
    WORKFLOW_PATH,
    PilotClaim,
    read_pilot_evidence,
    validate_pilot_ref,
    validate_pilot_workflow,
)
from verify_pr import EvidenceGitHub, Hold, require

REPOSITORY = "kburson/aitm"


def pilot_claim(scope) -> PilotClaim:
    require(
        scope.workflow_path == WORKFLOW_PATH,
        "Only the reviewed pilot workflow may dispatch.",
    )
    return PilotClaim(
        repository_id=scope.repository_id,
        workflow_id=scope.workflow_id,
        ref=scope.ref,
        candidate=scope.commit,
        tree=scope.tree,
        workflow_blob=scope.workflow_blob,
        workflow_sha256=scope.workflow_sha256,
        actor_id=scope.actor_id,
    )


def pilot_sender(github: EvidenceGitHub):
    def send(scope, nonce):
        claim = pilot_claim(scope)
        validate_pilot_ref(github, claim)
        return github._client().dispatch_delivery_workflow(
            scope.workflow_id,
            claim.branch,
            nonce,
            candidate_commit=scope.commit,
            candidate_tree=scope.tree,
        )

    return send


def main(argv=None):
    from aitm_core.cli.deliver import handle as deliver
    from aitm_core.delivery.dispatch_ledger import (
        DispatchHold,
        DispatchLedger,
        DispatchScope,
    )
    from aitm_core.delivery.dispatch_planning import (
        NativeDispatchPlanning,
        dispatch_installed,
    )
    from aitm_core.delivery.hosted_enrollment import (
        HostedEnrollment,
        enroll_before_pickup,
    )
    from aitm_core.models.common import LocalOutcome, PublicationOutcome
    from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable
    from aitm_core.services import ServicePorts
    from aitm_core.setup.init import _active_installation
    from aitm_core.setup.journal import state_directory
    from aitm_core.store.objects import GitCommandError, Repository
    from aitm_core.store.state_filesystem import STATE_FILESYSTEM
    from aitm_core.store.workspace import BindingConflict, Workspace

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("enroll", "dispatch", "deliver"))
    parser.add_argument("--story", required=True, type=int)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", required=True, type=int)
    parser.add_argument("--session", required=True)
    parser.add_argument("--spec", type=Path)
    parser.add_argument("--review")
    parser.add_argument("--merge-base")
    parser.add_argument("--method", choices=("fast-forward", "merge"))
    args = parser.parse_args(argv)
    github = EvidenceGitHub(REPOSITORY)

    def observer(scope, nonce, sent_at, acknowledged_run_id):
        from aitm_core.delivery.hosted_receipt import HostedRunEvidence

        try:
            evidence = read_pilot_evidence(
                github,
                pilot_claim(scope),
                nonce,
                sent_at=sent_at,
                acknowledged_run_id=acknowledged_run_id,
            )
        except Hold:
            return None
        return HostedRunEvidence.model_validate(evidence)

    ports = ServicePorts(hosted_validation_observation=observer)
    binding = (
        "--story",
        str(args.story),
        "--binding",
        args.binding,
        "--generation",
        str(args.generation),
        "--session",
        args.session,
    )
    try:
        if args.action == "deliver":
            if not (args.review and args.merge_base and args.method) or args.spec:
                raise DispatchHold(
                    "Delivery requires a review, merge base and exact method."
                )
            result = deliver(
                ("deliver",),
                (
                    *binding,
                    "--review",
                    args.review,
                    "--merge-base",
                    args.merge_base,
                    "--method",
                    args.method,
                ),
                ports=ports,
            )
            print(result.model_dump_json())
            return (
                0
                if (
                    result.local == LocalOutcome.COMPLETED
                    and result.publication == PublicationOutcome.VERIFIED
                )
                else 1
            )
        if args.spec is None:
            raise DispatchHold("An exact prospective scope is required.")
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-delivery-pilot")
        )
        authority = ReviewAuthority(
            Workspace(installation),
            args.story,
            args.binding,
            args.generation,
            args.session,
            ports,
        )
        raw = STATE_FILESYSTEM.read(args.spec)
        if args.action == "enroll":
            enrollment = HostedEnrollment.model_validate_json(raw)
            require(
                enrollment.workflow_path == WORKFLOW_PATH, "Incorrect pilot workflow."
            )
            validate_pilot_workflow(github, enrollment)
            result = {
                "enrollment": enrollment.operation,
                "planning_commit": enroll_before_pickup(authority, enrollment),
            }
        else:
            scope = DispatchScope.model_validate_json(raw)
            existing = (
                NativeDispatchPlanning(authority, scope).read(scope.operation).record
            )
            if existing is None or existing.sent_at is None:
                validate_pilot_ref(github, pilot_claim(scope))
            sent = dispatch_installed(authority, scope, pilot_sender(github))
            result = {
                "operation": sent.record.claim.scope.operation,
                "commitment": sent.record.claim.commitment,
                "sent_at": sent.record.sent_at,
                "acknowledged_run_id": sent.acknowledged_run_id,
            }
            if sent.acknowledged_run_id is None:
                ledger = DispatchLedger(state_directory(installation.repository))
                value = ledger.recover(sent.record.claim)
                evidence = observer(scope, value, sent.record.sent_at, None)
                if evidence is None:
                    print(dumps({"status": "pending", **result}))
                    return 1
                result["observed_run_id"] = evidence.run_id
    except (
        OSError,
        ValueError,
        GitCommandError,
        ReviewUnavailable,
        BindingConflict,
    ) as error:
        print(dumps({"status": "hold", "reason": str(error)}))
        return 1
    print(dumps({"status": "recorded", **result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
