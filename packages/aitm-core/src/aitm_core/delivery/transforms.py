"""Plan and independently approve deterministic squash and rebase objects."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from re import fullmatch
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import AwareDatetime, ConfigDict, Field, model_validator

from aitm_core.delivery.proofs import DeliveryReview, ProofRefs, RevisionMapping
from aitm_core.delivery.refresh import RefreshedDeliveryApplication, effective_source
from aitm_core.delivery.trees import (
    DeliveryTreeError,
    commit_and_parents,
    exact_merge_base,
    isolated_objects,
    merge_tree,
)
from aitm_core.models.attempts import AttemptFact, ObjectId, SourceSnapshot, Text
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.reviews.topology import (
    IdentityBinding,
    IdentityMapping,
    IdentityRelation,
    Participant,
    compare_participants,
    resolve_participant,
)
from aitm_core.store.objects import GitCommandError, Repository

TransformMethod = Literal["squash", "rebase"]


class TransformationRefused(ValueError):
    """The exact transformation cannot be planned or approved."""


class TransformationUnavailable(TransformationRefused):
    """A required registered observation or Git object is unavailable."""


class CommitActor(AttemptFact):
    name: Text
    email: Text
    when: AwareDatetime

    @model_validator(mode="after")
    def exact_actor(self) -> Self:
        if (
            not self.name.strip()
            or not fullmatch(r"[^<>\x00\r\n]+", self.name)
            or not fullmatch(r"[^<>\s\x00]+", self.email)
            or self.when.microsecond
            or self.when.utcoffset().total_seconds() % 60
        ):
            raise ValueError(
                "A reproducible Git identity and whole-second offset are required."
            )
        return self

    @property
    def header(self) -> bytes:
        return f"{self.name} <{self.email}> {int(self.when.timestamp())} {self.when:%z}".encode(
            "utf-8"
        )


class TransformInputs(AttemptFact):
    review: DeliveryReview
    target: DeliveryTarget
    previous_target: ObjectId
    merge_base: ObjectId
    method: TransformMethod
    committer: CommitActor
    squash_message: str | None = None
    application: RefreshedDeliveryApplication | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_inputs(self) -> Self:
        reviewed = effective_source(self.review, self.application)
        if (
            not isinstance(reviewed, CodeReviewSource)
            or self.review.activation_capture is None
            or (reviewed.repository, reviewed.scope, reviewed.base)
            != (self.target.repository, self.target.ref, self.previous_target)
            or (self.method == "squash") != (self.squash_message is not None)
            or self.squash_message is not None
            and (
                not self.squash_message.strip()
                or "\0" in self.squash_message
                or not self.squash_message.endswith("\n")
            )
        ):
            raise ValueError(
                "Transformation inputs must bind a reviewed target, source and exact strategy."
            )
        return self


class CommitConstruction(AttemptFact):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        ser_json_bytes="base64",
        val_json_bytes="base64",
    )

    tree: ObjectId
    parent: ObjectId
    author: bytes
    committer: bytes
    message: bytes

    @model_validator(mode="after")
    def valid_headers(self) -> Self:
        for value in (self.author, self.committer):
            if not fullmatch(rb"[^<>\0\r\n]+ <[^<>\s\0]+> [0-9]+ [+-][0-9]{4}", value):
                raise ValueError("Git identity headers are not reproducible.")
        if b"\0" in self.message:
            raise ValueError("Git message cannot contain NUL bytes.")
        return self

    @property
    def raw(self) -> bytes:
        start = f"tree {self.tree}\nparent {self.parent}\n".encode("ascii")
        return (
            start
            + b"author "
            + self.author
            + b"\ncommitter "
            + self.committer
            + b"\n\n"
            + self.message
        )


class TransformationPlan(AttemptFact):
    schema_version: Literal["aitm.transformation-plan/v1"] = Field(
        default="aitm.transformation-plan/v1", alias="schema"
    )
    inputs: TransformInputs
    construction: Annotated[tuple[CommitConstruction, ...], Field(min_length=1)]
    mapping: Annotated[tuple[RevisionMapping, ...], Field(min_length=1)]

    @model_validator(mode="after")
    def exact_shape(self) -> Self:
        source = self.inputs.review.reviewed
        assert isinstance(source, CodeReviewSource)
        results = tuple(row.result for row in self.mapping)
        if self.mapping[-1].source != SourceSnapshot(
            commit=source.head, tree=source.tree
        ) or len({row.source.commit for row in self.mapping}) != len(self.mapping):
            raise ValueError(
                "Transformation mapping disagrees with reviewed source history."
            )
        if self.inputs.method == "squash":
            if len(self.construction) != 1 or len(set(results)) != 1:
                raise ValueError(
                    "An exact squash has one result for the ordered source history."
                )
            results = results[-1:]
        if (
            len(self.construction) != len(results)
            or tuple(item.tree for item in self.construction)
            != tuple(row.tree for row in results)
            or tuple(item.parent for item in self.construction)
            != (self.inputs.previous_target, *(row.commit for row in results[:-1]))
        ):
            raise ValueError(
                "Transformation construction disagrees with ordered result mapping."
            )
        return self

    @property
    def result(self) -> SourceSnapshot:
        return self.mapping[-1].result

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


class ApprovalObservation(AttemptFact):
    plan_digest: DIGEST
    expected_result: SourceSnapshot
    reviewer: Participant
    proof_refs: ProofRefs


@dataclass(frozen=True, slots=True)
class ApprovalAuthority:
    """Authoritative implementing membership and documented identities from the caller."""

    implementations: tuple[Participant, ...]
    identities: IdentityMapping
    independence: Literal["distinct-session", "distinct-provider"]


class ApprovedTransformation(AttemptFact):
    schema_version: Literal["aitm.approved-transformation/v1"] = Field(
        default="aitm.approved-transformation/v1", alias="schema"
    )
    plan: TransformationPlan
    approval: ApprovalObservation

    @model_validator(mode="after")
    def exact_approval(self) -> Self:
        if (self.approval.plan_digest, self.approval.expected_result) != (
            self.plan.digest,
            self.plan.result,
        ):
            raise ValueError(
                "Approval differs from the exact transformation or expected result."
            )
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


ApprovalObserver = Callable[[TransformationPlan], ApprovalObservation | None]


def _current_target(repo: Repository, inputs: TransformInputs) -> None:
    ref = inputs.target.ref
    repo.validate_ref_name(ref)
    actual = repo._run("show-ref", "--verify", "--hash", ref)
    if (
        repo._run("symbolic-ref", "-q", ref).returncode != 1
        or actual.returncode
        or actual.stdout.strip().decode("ascii") != inputs.previous_target
    ):
        raise TransformationRefused(
            "The literal target does not match the pinned previous target."
        )


def _linear_source(
    repo: Repository, head: str, base: str
) -> tuple[tuple[SourceSnapshot, str], ...]:
    original = []
    cursor = head
    while cursor != base:
        snapshot, parents = commit_and_parents(repo, cursor)
        if len(parents) != 1:
            raise TransformationRefused(
                "The reviewed source must be a linear history from the pinned merge base."
            )
        cursor = parents[0]
        original.append((snapshot, cursor))
    if not original:
        raise TransformationRefused(
            "No reviewed source commits are available to transform."
        )
    return tuple(reversed(original))


def _original_author(repo: Repository, snapshot: SourceSnapshot) -> tuple[bytes, bytes]:
    headers, separator, message = repo.read_commit_object(snapshot.commit).partition(
        b"\n\n"
    )
    authors = [
        header.removeprefix(b"author ")
        for header in headers.split(b"\n")
        if header.startswith(b"author ")
    ]
    if (
        len(authors) != 1
        or not separator
        or any(header.startswith(b"encoding ") for header in headers.split(b"\n"))
    ):
        raise TransformationRefused(
            "An original source commit has unsupported author or encoding metadata."
        )
    return authors[0], message


def _construct(repo: Repository, material: CommitConstruction) -> SourceSnapshot:
    commit = repo.write_commit_object(material.raw)
    return SourceSnapshot(commit=commit, tree=material.tree)


def _plan_in_objects(repo: Repository, inputs: TransformInputs) -> TransformationPlan:
    source = inputs.review.reviewed
    assert isinstance(source, CodeReviewSource)
    if exact_merge_base(repo, inputs.previous_target, source.head) != inputs.merge_base:
        raise TransformationRefused(
            "The literal merge base differs from the pinned basis."
        )
    history = _linear_source(repo, source.head, inputs.merge_base)
    if history[-1][0] != SourceSnapshot(commit=source.head, tree=source.tree):
        raise TransformationRefused(
            "The reviewed source tree differs from the retained source."
        )
    parent = inputs.previous_target
    signer = inputs.committer.header
    if inputs.method == "squash":
        material = CommitConstruction(
            tree=merge_tree(repo, parent, source.head, inputs.merge_base),
            parent=parent,
            author=signer,
            committer=signer,
            message=inputs.squash_message.encode("utf-8"),
        )
        result = _construct(repo, material)
        return TransformationPlan(
            inputs=inputs,
            construction=(material,),
            mapping=tuple(
                RevisionMapping(source=original, result=result)
                for original, _ in history
            ),
        )

    construction = []
    mapping = []
    for original, original_parent in history:
        author, message = _original_author(repo, original)
        material = CommitConstruction(
            tree=merge_tree(repo, parent, original.commit, original_parent),
            parent=parent,
            author=author,
            committer=signer,
            message=message,
        )
        result = _construct(repo, material)
        construction.append(material)
        mapping.append(RevisionMapping(source=original, result=result))
        parent = result.commit
    return TransformationPlan(
        inputs=inputs, construction=tuple(construction), mapping=tuple(mapping)
    )


def plan_transformation(
    repo: Repository, inputs: TransformInputs
) -> TransformationPlan:
    """Compute exact Git objects without writing the caller's objects, refs, or index."""
    _current_target(repo, inputs)
    try:
        with isolated_objects(repo) as scratch:
            planned = _plan_in_objects(scratch, inputs)
    except DeliveryTreeError as error:
        raise TransformationRefused(str(error)) from error
    except (OSError, GitCommandError) as error:
        raise TransformationUnavailable(str(error)) from error
    _current_target(repo, inputs)
    return planned


def _independence(authority: ApprovalAuthority, approval: ApprovalObservation) -> None:
    if not authority.implementations:
        raise TransformationUnavailable(
            "Authoritative transformation implementing membership is unavailable."
        )
    for implementer in authority.implementations:
        relation = compare_participants(
            approval.reviewer, implementer, authority.identities
        )
        if relation != IdentityRelation.DISTINCT:
            raise TransformationRefused(
                f"Transformation approval independence is {relation}."
            )
        if authority.independence == "distinct-provider":
            writer = resolve_participant(implementer, authority.identities)
            reviewer = resolve_participant(approval.reviewer, authority.identities)
            if (
                not isinstance(writer, IdentityBinding)
                or not isinstance(reviewer, IdentityBinding)
                or writer.provider_family == reviewer.provider_family
            ):
                raise TransformationRefused(
                    "Transformation approval requires distinct provider families."
                )


def approve_transformation(
    repo: Repository,
    current: TransformInputs,
    plan: TransformationPlan,
    authority: ApprovalAuthority,
    observer: ApprovalObserver | None,
) -> ApprovedTransformation:
    """Bind the exact current plan and expected result to an independent observation."""
    if plan.inputs != current:
        raise TransformationRefused(
            "Transformation strategy, target, base or source has changed."
        )
    if plan_transformation(repo, current) != plan:
        raise TransformationRefused("The exact transformation cannot be reproduced.")
    approval = observer(plan) if observer is not None else None
    if not isinstance(approval, ApprovalObservation):
        raise TransformationUnavailable(
            "Registered transformation approval is unavailable."
        )
    if (approval.plan_digest, approval.expected_result) != (plan.digest, plan.result):
        raise TransformationRefused(
            "Approval does not cover the exact plan and expected result."
        )
    _independence(authority, approval)
    _current_target(repo, current)
    return ApprovedTransformation(plan=plan, approval=approval)


def materialize_transformation(
    repo: Repository, current: TransformInputs, approved: ApprovedTransformation
) -> SourceSnapshot:
    """Install only the reproduced exact objects. The delivery owner still controls refs."""
    if approved.plan.inputs != current:
        raise TransformationRefused(
            "Transformation strategy, target, base or source has changed."
        )
    _current_target(repo, current)
    reviewed = current.review.reviewed
    assert isinstance(reviewed, CodeReviewSource)
    try:
        with isolated_objects(repo) as scratch:
            reproduced = _plan_in_objects(scratch, current)
            if (
                approved.plan != reproduced
                or approved.approval.expected_result != reproduced.result
            ):
                raise TransformationRefused(
                    "The approved transformation cannot be reproduced."
                )
            result = reproduced.result
            pack = scratch.pack_transformation_objects(
                result.commit,
                previous_target=current.previous_target,
                reviewed_head=reviewed.head,
            )
        _current_target(repo, current)
        repo.import_object_pack(pack)
        if commit_and_parents(repo, result.commit)[0] != result:
            raise TransformationRefused(
                "The materialized Git result disagrees with the approved object."
            )
    except DeliveryTreeError as error:
        raise TransformationRefused(str(error)) from error
    except (OSError, GitCommandError) as error:
        raise TransformationUnavailable(str(error)) from error
    _current_target(repo, current)
    return result
