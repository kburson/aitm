"""Serialize clone-local worktree bindings and recover exact authored bytes."""

import json
from contextlib import AbstractContextManager
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path, PurePosixPath
from typing import Callable, Literal
from uuid import uuid4

from aitm_core.entities import entity_matches
from aitm_core.models.attempts import (
    BindingPurpose,
    EvidenceOperation,
    RecoveryAuthority,
    SourceSnapshot,
)
from aitm_core.models.binding import (
    Binding,
    BoundPath,
    EntityRef,
    StoryRef,
    allows_authored,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.operations import story_event_path
from aitm_core.reviews.topology import Participant
from aitm_core.services import PolicyPreflight, preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.fetch import _direct_ref, _is_ancestor
from aitm_core.store.gate import (
    RefIdentity,
    RefMutationKind,
    _atomic_write,
    _state_record_bytes,
    _worktrees,
    ref_gate,
)
from aitm_core.store.installation import Installation
from aitm_core.store.refs import GitRefAdapter, RefUpdate
from aitm_core.store.state_filesystem import STATE_FILESYSTEM, StateFilesystem
from aitm_core.store.validation import validate_history
from aitm_core.store.workspace_filesystem import BindingConflict as BindingConflict
from aitm_core.store.workspace_filesystem import (
    PosixWorkspaceFilesystem,
    WorkspaceFilesystem,
)

_HOLDER_PURPOSES = {BindingPurpose.IMPLEMENTATION, BindingPurpose.DELIVERABLE}


_WORKSPACE_FILESYSTEM: WorkspaceFilesystem = PosixWorkspaceFilesystem()


class AuthorityUnavailable(ValueError):
    """No validated authority was supplied for this purpose."""


@dataclass(frozen=True, slots=True)
class AuthorityRef:
    identity: str
    lookup: Callable[[str], RecoveryAuthority | None]


@dataclass(frozen=True, slots=True)
class BindRequest:
    installation: Installation
    scope: StoryRef | EntityRef
    purpose: BindingPurpose
    session: str
    paths: tuple[str, ...] = ()
    attempt: str | None = None
    branch: str | None = None
    source: SourceSnapshot | None = None
    branch_mode: Literal["existing", "create", "scrap", "refactor"] = "existing"
    authority: AuthorityRef | None = None
    capabilities: tuple[EvidenceOperation, ...] = ()
    participant: Participant | None = None


def digest(data: bytes | None) -> str | None:
    return sha256(data).hexdigest() if data is not None else None


def read_workspace(root: Path, path: str) -> bytes | None:
    return _WORKSPACE_FILESYSTEM.read(root, path)


def read_stable_workspace(root: Path, path: str) -> tuple[bytes, bool]:
    return _WORKSPACE_FILESYSTEM.read_stable(root, path)


def _materialize(
    root: Path,
    path: str,
    data: bytes,
    mode: int = 0o644,
    *,
    observed: bytes | None = None,
) -> None:
    _WORKSPACE_FILESYSTEM.materialize(root, path, data, mode, observed=observed)


class Workspace:
    """Binding authority stays in the Git common directory."""

    def __init__(
        self,
        installation: Installation,
        *,
        filesystem: WorkspaceFilesystem | None = None,
        sync_receipts: StateFilesystem | None = None,
    ):
        self.installation = installation
        self.filesystem = _WORKSPACE_FILESYSTEM if filesystem is None else filesystem
        self.sync_receipts = (
            STATE_FILESYSTEM if sync_receipts is None else sync_receipts
        )
        self.repo = installation.repository
        self.state = state_directory(self.repo) / "bindings"

    def _key(self, scope: StoryRef | EntityRef) -> str:
        identity = (
            f"story:{scope.story}"
            if isinstance(scope, StoryRef)
            else f"entity:{scope.identity}"
        )
        return sha256(
            f"{self.installation.store.store_uuid}\0{identity}".encode()
        ).hexdigest()

    def _record(self, scope: StoryRef | EntityRef) -> Path:
        return self.state / f"{self._key(scope)}.json"

    def lock(self) -> AbstractContextManager[None]:
        return STATE_FILESYSTEM.lock(self.state / "authority.lock")

    def _claim_path(self, scope: StoryRef | EntityRef) -> Path:
        return self.state / "implementation-claims" / self._key(scope) / "pending.json"

    def _read_binding_bytes(self, path: str) -> bytes | None:
        try:
            return self.filesystem.read_stable(self.state, path)[0]
        except FileNotFoundError:
            return None

    def lookup(self, scope: StoryRef | EntityRef) -> Binding | None:
        path = self._claim_path(scope).relative_to(self.state).as_posix()
        if self.filesystem.has_entry(self.state, path):
            raise BindingConflict("A binding handoff awaits verification.")
        return self._lookup(scope)

    def _lookup(self, scope: StoryRef | EntityRef) -> Binding | None:
        raw = self._read_binding_bytes(self._record(scope).name)
        if raw is None:
            return None
        value = Binding.model_validate_json(raw)
        if value.scope != scope or value.anchor != self.installation.store:
            raise BindingConflict(
                "Binding authority belongs to another scope or routing anchor."
            )
        if value.active and isinstance(scope, EntityRef):
            current = self.repo.tip()
            if not entity_matches(
                scope,
                self.repo.read_blobs(current.tree, (scope.document,))[scope.document],
            ):
                return value.model_copy(update={"active": False})
        return value

    def entity_scope(self, handle: str, identity: str) -> EntityRef:
        for path in self.filesystem.list_binding_records(self.state):
            raw, _ = self.filesystem.read_stable(self.state, path)
            record = Binding.model_validate_json(raw)
            if (
                record.identity == identity
                and record.anchor == self.installation.store
                and isinstance(record.scope, EntityRef)
                and handle in {record.scope.identity, record.scope.document}
            ):
                return record.scope
        raise BindingConflict("The entity handle and binding receipt do not match.")

    def verify_binding_worktree(self, value: Binding) -> None:
        root = Path(value.worktree)
        other = type(self.repo)(root, self.repo.ref)
        if other.identity != self.repo.identity or Workspace(
            replace(self.installation, repository=other), filesystem=self.filesystem
        )._coordinates() != (value.worktree, value.git_directory):
            raise BindingConflict("The bound worktree identity cannot be verified.")

    def _coordinates(self) -> tuple[str, str]:
        return self.repo.worktree_coordinates()

    def require(
        self, scope: StoryRef | EntityRef, identity: str, generation: int, session: str
    ) -> Binding:
        """Require the current holder and exact worktree identity while holding lock."""
        value = self.lookup(scope)
        root, directory = self._coordinates()
        if (
            value is None
            or not value.active
            or value.identity != identity
            or value.generation != generation
            or value.session != session
            or value.worktree != root
            or value.git_directory != directory
        ):
            raise BindingConflict(
                "The binding receipt is stale or belongs to another holder."
            )
        return value

    def persist(self, binding: Binding) -> None:
        self.filesystem.replace_binding(
            self.state,
            self._record(binding.scope).name,
            _state_record_bytes(binding.model_dump(mode="json")),
        )

    def _branch_claim(self, request: BindRequest, previous: Binding | None) -> str:
        assert request.branch is not None and request.source is not None
        generation = previous.generation + 1 if previous is not None else 1
        identity = "\0".join(
            (
                self._key(request.scope),
                str(generation),
                request.session,
                request.branch,
                request.source.commit,
                request.attempt or "",
            )
        )
        return f"refs/aitm/binding-branches/{sha256(identity.encode()).hexdigest()}"

    def _source(
        self,
        request: BindRequest,
        previous: Binding | None,
        root: str,
        *,
        checked: PolicyPreflight | None = None,
    ) -> tuple[str | None, SourceSnapshot | None, RecoveryAuthority | None]:
        if request.purpose == BindingPurpose.EVIDENCE:
            if request.paths or request.branch is not None or request.authority is None:
                raise AuthorityUnavailable(
                    "Evidence binding requires existing recovery authority and no authored paths or branch mutation."
                )
            authority = request.authority.lookup(request.authority.identity)
            retired = previous if previous is not None else self.lookup(request.scope)
            if (
                not isinstance(authority, RecoveryAuthority)
                or authority.authority_id != request.authority.identity
                or authority.attempt != request.attempt
                or authority.source != request.source
                or retired is None
                or authority.ended_generation != retired.generation
                or retired.attempt != authority.attempt
                or retired.source != authority.source
                or not set(request.capabilities).issubset(authority.allowed)
            ):
                raise AuthorityUnavailable(
                    "No current validated authority covers this evidence binding."
                )
            return None, authority.source, authority
        if request.authority is not None or request.capabilities:
            raise ValueError("Recovery authority applies only to the evidence purpose.")
        if request.purpose == BindingPurpose.DELIVERABLE:
            from aitm_core.store.deliverable_binding import observe_deliverable_source

            if (
                not isinstance(request.scope, StoryRef)
                or not (request.attempt or "").strip()
                or request.branch is not None
                or request.branch_mode != "existing"
                or request.source is None
                or request.participant is None
                or request.participant.session != request.session
                or not all(
                    value.strip()
                    for value in (
                        request.participant.namespace,
                        request.participant.provider,
                    )
                )
            ):
                raise ValueError(
                    "Deliverable binding requires a Spike, attempt, branchless source, "
                    "and comparable session participant."
                )
            return (
                None,
                observe_deliverable_source(
                    self.installation, request.source, checked=checked
                ),
                None,
            )
        if request.purpose != BindingPurpose.IMPLEMENTATION:
            if request.branch is not None:
                raise ValueError(
                    "Only implementation can select an implementation branch."
                )
            return None, request.source, None
        if (
            not isinstance(request.scope, StoryRef)
            or not request.attempt
            or not request.branch
            or request.source is None
        ):
            raise ValueError(
                "Implementation binding requires a story, attempt, branch and pinned source."
            )
        branch = request.branch
        if not branch.startswith("refs/heads/"):
            raise ValueError("Implementation requires a fully qualified local branch.")
        self.repo.validate_ref_name(branch)
        if branch in {self.repo.ref, self.installation.store.code_default_ref}:
            raise ValueError(
                "Planning and default branches cannot become implementation branches."
            )
        observed = _direct_ref(self.repo, branch)
        if observed is not None and any(
            Path(path).resolve() != Path(root)
            for path in _worktrees(self.repo, RefIdentity(branch))
        ):
            raise BindingConflict(
                "The implementation branch belongs to another worktree."
            )
        if request.branch_mode == "refactor" and (
            previous is None or previous.branch != branch
        ):
            raise BindingConflict(
                "Refactor must retain the recorded implementation branch."
            )
        admitted = (
            self.installation.validated_code_ref
            or self.installation.store.code_default_ref
        )
        dest = _direct_ref(self.repo, admitted)
        if (
            dest is None
            or self.repo._run("merge-base", dest, request.source.commit).returncode
            or _is_ancestor(
                self.repo, self.installation.store.root_commit, request.source.commit
            )
            is True
        ):
            raise BindingConflict(
                "The pinned implementation branch is outside code history."
            )
        if request.branch_mode in {"create", "scrap"}:
            if request.branch_mode == "scrap" and (
                previous is None
                or previous.branch is None
                or previous.branch == branch
                or previous.attempt == request.attempt
            ):
                raise BindingConflict(
                    "Scrap requires a fresh attempt and implementation branch."
                )
            if (
                request.branch_mode == "create"
                and previous is not None
                and previous.branch is not None
            ):
                raise BindingConflict(
                    "Use explicit scrap or refactor for an existing implementation binding."
                )
            if observed is not None and (
                observed != request.source.commit
                or _direct_ref(self.repo, self._branch_claim(request, previous))
                != observed
            ):
                raise BindingConflict(
                    "The new branch name already belongs to another operation."
                )
            if _is_ancestor(self.repo, request.source.commit, dest) is not True:
                raise BindingConflict(
                    "The pinned new branch baseline is outside admitted code history."
                )
        elif observed != request.source.commit:
            raise BindingConflict(
                "The existing implementation branch differs from the pinned head."
            )
        if not self.repo.is_commit(request.source.commit):
            raise ValueError("Implementation requires a commit object.")
        if self.repo.read_tree(request.source.commit).tree != request.source.tree:
            raise BindingConflict(
                "The implementation tree differs from the pinned source."
            )
        return branch, request.source, None

    def _plan(self, request: BindRequest, previous: Binding | None):
        observation = preflight_policy(self.installation, cached=True)
        if observation.outcome != LocalOutcome.COMPLETED:
            raise BindingConflict(
                observation.reason or "The installed policy is not current."
            )
        revision = observation.views.planning.observed_commit
        if revision is None:
            raise BindingConflict("Planning history is unavailable.")
        tip = self.repo.read_tree(revision)
        anchor = self.installation.store
        if self.installation.validated_code_ref is not None:
            anchor = anchor.model_copy(
                update={"code_default_ref": self.installation.validated_code_ref}
            )
        history = validate_history(anchor, revision, repository=self.repo)
        if history.outcome != LocalOutcome.COMPLETED:
            raise BindingConflict(
                history.reason or "Planning history cannot authorize a binding."
            )
        known = (
            story_event_path(request.scope.story)
            if isinstance(request.scope, StoryRef)
            else request.scope.document
        )
        names = self.repo.tree_path_names(tip.tree)
        if known not in names:
            raise BindingConflict(
                "The binding scope is absent from the pinned planning tree."
            )
        if isinstance(request.scope, EntityRef) and not entity_matches(
            request.scope, self.repo.read_blobs(tip.tree, (known,))[known]
        ):
            raise BindingConflict(
                "The planning document has a different entity identity."
            )
        paths = request.paths
        if (
            not paths
            and previous is not None
            and request.purpose != BindingPurpose.EVIDENCE
        ):
            paths = tuple(item.path for item in previous.paths)
        if not paths and request.purpose == BindingPurpose.PLANNING:
            prefix = PurePosixPath(known).parent.as_posix() + "/"
            paths = tuple(
                path
                for path in names
                if path.startswith(prefix) and allows_authored(request.scope, path)
            )
        paths = tuple(sorted(paths))
        if len(paths) != len(set(paths)) or any(
            not allows_authored(request.scope, path) for path in paths
        ):
            raise ValueError(
                "Binding allowlist includes a duplicate or a path outside authored ownership."
            )
        return tip, self.repo.read_blobs(tip.tree, paths)

    def _deliverable_custody(self, request, previous, tip) -> None:
        deliverable = request.purpose == BindingPurpose.DELIVERABLE
        if not deliverable and (
            previous is None or previous.purpose != BindingPurpose.DELIVERABLE
        ):
            return
        from aitm_core.reducers.evidence import qualify_deliverable_holder
        from aitm_core.rules.trips import current_attempt
        from aitm_core.store.backend import _replay

        assert isinstance(request.scope, StoryRef)
        path = story_event_path(request.scope.story)
        state = _replay(
            request.scope.story, self.repo.read_blobs(tip.tree, (path,))[path]
        )
        if getattr(state.domains.get("lifecycle"), "kind", None) != "spike":
            raise BindingConflict("Deliverable custody requires a retained Spike.")
        attempt = current_attempt(state)
        if (
            attempt is not None
            and not attempt.closed
            and (
                not deliverable
                or previous is None
                or (previous.attempt, previous.source)
                != (request.attempt, request.source)
                or not qualify_deliverable_holder(
                    state,
                    previous.model_copy(update={"active": True}),
                    authority_store=self.installation.store.store_uuid,
                    authority_ref=self.repo.ref,
                )
            )
        ):
            raise BindingConflict(
                "The open Spike requires its exact deliverable predecessor."
            )

    def _claim(
        self,
        request: BindRequest,
        previous: Binding | None,
        *,
        stage: bool = False,
        checked: PolicyPreflight | None = None,
    ) -> Binding:
        root, directory = self._coordinates()
        if request.installation != self.installation:
            raise BindingConflict("Request targets a different installation.")
        if not request.session.strip():
            raise ValueError("Binding requires an attributable session.")
        if request.purpose == BindingPurpose.DELIVERABLE and checked is None:
            checked = preflight_policy(self.installation)
        with ref_gate(self.repo, RefIdentity(self.repo.ref), RefMutationKind.PLANNING):
            branch, source, authority = self._source(
                request, previous, root, checked=checked
            )
            tip, blobs = self._plan(request, previous)
            self._deliverable_custody(request, previous, tip)
            if request.purpose == BindingPurpose.IMPLEMENTATION:
                from aitm_core.machine.delivery_fence import implementation_binding_hold
                from aitm_core.store.backend import _replay

                assert isinstance(request.scope, StoryRef)
                story = request.scope.story
                path = story_event_path(story)
                raw = self.repo.read_blobs(tip.tree, (path,))[path]
                if raw:
                    from aitm_core.rules.trips import current_attempt

                    state = _replay(story, raw)
                    if reason := implementation_binding_hold(state):
                        raise AuthorityUnavailable(reason)
                    attempt = current_attempt(state)
                    if (
                        attempt is not None
                        and attempt.recovery is not None
                        and attempt.recovery.origin is not None
                    ):
                        raise AuthorityUnavailable(
                            "Evidence recovery fences implementation binding."
                        )
            bases = []
            same_worktree = previous is not None and (
                previous.worktree,
                previous.git_directory,
            ) == (root, directory)
            old_paths = (
                {item.path: item for item in previous.paths}
                if previous is not None and same_worktree
                else {}
            )
            if request.purpose != BindingPurpose.EVIDENCE:
                for path, data in blobs.items():
                    old = old_paths.get(path)
                    local = self.filesystem.read(Path(root), path)
                    # Keep an existing editor's unseen or unsynced bytes and
                    # their original per-file base when only the lease changes.
                    if (
                        old is not None
                        and local != data
                        and (local is not None or old.digest is not None)
                    ):
                        bases.append(old)
                        continue
                    if data is not None:
                        self.filesystem.materialize(Path(root), path, data)
                    bases.append(
                        BoundPath(path=path, digest=digest(data), revision=tip.revision)
                    )
                if isinstance(request.scope, StoryRef):
                    preview = str(
                        PurePosixPath(story_event_path(request.scope.story)).with_name(
                            "story.md"
                        )
                    )
                    content = self.repo.read_blobs(tip.tree, (preview,))[preview]
                    if content is not None and (
                        not same_worktree
                        or self.filesystem.read(Path(root), preview) is None
                    ):
                        self.filesystem.materialize(
                            Path(root), preview, content, mode=0o444
                        )
            if (
                branch is not None
                and request.branch_mode in {"create", "scrap"}
                and _direct_ref(self.repo, branch) is None
            ):
                assert source is not None
                marker = self._branch_claim(request, previous)
                GitRefAdapter(self.repo).apply_transaction(
                    (
                        RefUpdate(RefIdentity(branch), source.commit, None),
                        RefUpdate(RefIdentity(marker), source.commit, None),
                    )
                )
            value = Binding(
                identity=previous.identity
                if previous is not None
                else sha256(
                    f"{self.repo.identity}\0{self._key(request.scope)}".encode()
                ).hexdigest(),
                generation=previous.generation + 1 if previous is not None else 1,
                anchor=self.installation.store,
                scope=request.scope,
                purpose=request.purpose,
                session=request.session,
                worktree=root,
                git_directory=directory,
                planning=SourceSnapshot(commit=tip.revision, tree=tip.tree),
                paths=tuple(bases),
                attempt=request.attempt,
                branch=branch,
                source=source,
                recovery_authority=authority.authority_id
                if authority is not None
                else None,
                capabilities=request.capabilities,
            )
            if not stage:
                self._observe(value)
                self.persist(value)
            return value

    def _observe(self, value: Binding) -> None:
        key = (
            value.scope.story
            if isinstance(value.scope, StoryRef)
            else self._key(value.scope)
        )
        path = f".aitm/.state/{key}.json"
        root = Path(value.worktree)
        # Resolve the recorded identity and generation through require() before use.
        observation = value.model_dump(mode="json", exclude={"active", "identity"})
        observation.update(schema="aitm.binding-observation/v1", binding=value.identity)
        current = self.filesystem.read(root, path)
        if current is not None:
            try:
                prior = json.loads(current)
                if (
                    prior["schema"] != observation["schema"]
                    or prior["binding"] != value.identity
                    or prior["worktree"] != value.worktree
                    or prior["git_directory"] != value.git_directory
                    or type(prior["generation"]) is not int
                    or not 0 < prior["generation"] <= value.generation
                ):
                    raise ValueError("Unexpected binding observation.")
            except (KeyError, ValueError, TypeError) as error:
                raise BindingConflict(
                    f"Unrecognized binding observation at {path}."
                ) from error
        data = (json.dumps(observation, sort_keys=True) + "\n").encode()
        self.filesystem.materialize(root, path, data, observed=current)

    def _implementation_claim(
        self,
        request: BindRequest,
        previous: Binding | None,
        export: Path | None,
        identity: str,
        *,
        provisional: bool = False,
    ) -> tuple[Binding, Path | None]:
        from aitm_core.store.binding_history import (
            claim_bytes,
            complete_claim,
            prepare_claim,
        )

        checked = preflight_policy(self.installation)
        if checked.outcome != LocalOutcome.COMPLETED:
            raise AuthorityUnavailable(
                checked.reason
                or "Implementation binding requires fresh planning authority."
            )
        if provisional:
            from aitm_core.rules.provisional_implementation import (
                candidate_from_request,
            )

            candidate, _, _ = candidate_from_request(
                self, request, previous, checked, self.repo.tip()
            )
            claim = prepare_claim(
                self, request, candidate, previous, identity, export, provisional=True
            )
        else:
            candidate = (
                self._claim(request, previous, stage=True, checked=checked)
                if request.purpose == BindingPurpose.DELIVERABLE
                else self._claim(request, previous, stage=True)
            )
            claim = prepare_claim(self, request, candidate, previous, identity, export)
        path = self._claim_path(request.scope).relative_to(self.state).as_posix()
        raw = claim_bytes(claim)
        self.filesystem.stage_claim(self.state, path, raw)
        binding = complete_claim(self, claim)
        self.filesystem.finish_claim(self.state, path, f"{identity}.json", raw)
        return binding, export

    def _retry_implementation(
        self, request: BindRequest, prior: tuple[str, int] | None
    ) -> tuple[Binding, Path | None] | None:
        from aitm_core.store.binding_history import (
            ImplementationClaim,
            claim_identity,
            complete_claim,
        )

        path = self._claim_path(request.scope).relative_to(self.state)
        identity = claim_identity(self, request, prior)
        completed = f"{identity}.json"
        raw = self._read_binding_bytes(path.as_posix())
        if raw is not None:
            claim = ImplementationClaim.model_validate_json(raw)
            if claim.operation.operation_id != identity:
                raise BindingConflict(
                    f"A different {request.purpose} handoff awaits verification."
                )
            if self._lookup(request.scope) not in (claim.prior, claim.binding):
                raise BindingConflict(
                    f"The staged {request.purpose} lease has different custody."
                )
            binding = complete_claim(self, claim)
            self.filesystem.finish_claim(self.state, path.as_posix(), completed, raw)
        elif prior is not None or request.purpose == BindingPurpose.DELIVERABLE:
            raw = self._read_binding_bytes(path.with_name(completed).as_posix())
            if raw is None:
                return None
            claim = ImplementationClaim.model_validate_json(raw)
            binding = self._lookup(request.scope)
            if binding != claim.binding:
                raise BindingConflict(
                    f"The recovered {request.purpose} lease is no longer current."
                )
            from aitm_core.store.binding_history import provisional_claim

            if request.purpose == BindingPurpose.DELIVERABLE or provisional_claim(
                claim
            ):
                complete_claim(self, claim, activate=False)
        else:
            return None
        return binding, Path(claim.export) if claim.export is not None else None

    def bind(self, request: BindRequest) -> Binding:
        return self.bind_purpose(request.purpose, request.authority, request=request)

    def bind_purpose(
        self,
        purpose: BindingPurpose,
        authority: AuthorityRef | None,
        *,
        request: BindRequest,
    ) -> Binding:
        request = replace(request, purpose=purpose, authority=authority)
        if request.purpose == BindingPurpose.EVIDENCE and request.authority is None:
            raise AuthorityUnavailable(
                "Evidence binding requires existing recovery authority."
            )
        with self.lock():
            if request.purpose in _HOLDER_PURPOSES:
                from aitm_core.store.binding_history import claim_identity

                existing = self._retry_implementation(request, None)
                if existing is not None:
                    return existing[0]
            previous = self.lookup(request.scope)
            if previous is not None and previous.active:
                raise BindingConflict(
                    f"Binding held by {previous.session} at generation {previous.generation}."
                )
            if isinstance(request.scope, EntityRef):
                for path in self.filesystem.list_binding_records(self.state):
                    raw, _ = self.filesystem.read_stable(self.state, path)
                    existing = Binding.model_validate_json(raw)
                    if (
                        existing.active
                        and existing.anchor == self.installation.store
                        and isinstance(existing.scope, EntityRef)
                        and existing.scope.document == request.scope.document
                    ):
                        raise BindingConflict(
                            "The entity document already has an active holder."
                        )
            if request.purpose in _HOLDER_PURPOSES:
                if previous is not None and previous.attempt == request.attempt:
                    raise BindingConflict(
                        "Use exact prior lease coordinates for implementation recovery."
                    )
                stable_id = claim_identity(self, request, None)
                return self._implementation_claim(request, previous, None, stable_id)[0]
            return self._claim(request, previous)

    def recover_binding(
        self, request: BindRequest, identity: str, expected_generation: int
    ) -> tuple[Binding, Path]:
        if request.purpose == BindingPurpose.EVIDENCE and request.authority is None:
            raise AuthorityUnavailable(
                "Evidence binding requires existing recovery authority."
            )
        with self.lock():
            stable_id = None
            if request.purpose in _HOLDER_PURPOSES:
                from aitm_core.store.binding_history import claim_identity

                coordinates = (identity, expected_generation)
                existing = self._retry_implementation(request, coordinates)
                if existing is not None:
                    binding, export = existing
                    assert export is not None
                    return binding, export
                stable_id = claim_identity(self, request, coordinates)
            previous = self.lookup(request.scope)
            if (
                previous is None
                or (
                    not previous.active
                    and (request.purpose, previous.purpose)
                    != (BindingPurpose.DELIVERABLE, BindingPurpose.DELIVERABLE)
                )
                or (previous.identity, previous.generation)
                != (identity, expected_generation)
            ):
                raise BindingConflict(
                    "The binding recovery identity or generation is stale."
                )
            root = Path(previous.worktree)
            self.verify_binding_worktree(previous)
            export = (
                self.state
                / "recovery"
                / previous.identity
                / str(previous.generation)
                / (stable_id or uuid4().hex)
            )
            if (
                request.purpose == BindingPurpose.IMPLEMENTATION
                and isinstance(previous, Binding)
                and previous.purpose == BindingPurpose.PLANNING
            ):
                from aitm_core.rules.provisional_implementation import (
                    is_adoption_request,
                )

                if is_adoption_request(self, request, previous):
                    return self._implementation_claim(
                        request, previous, export, stable_id, provisional=True
                    )[0], export
            self.filesystem.provision_recovery_export(
                export, reuse=stable_id is not None
            )
            removed = []
            for selected in previous.paths:
                data = self.filesystem.read(root, selected.path)
                if data is None and selected.digest is not None:
                    removed.append(selected.path)
                elif data is not None and digest(data) != selected.digest:
                    self.filesystem.materialize(export, selected.path, data)
            _atomic_write(
                export / "receipt.json",
                {
                    "binding": previous.identity,
                    "generation": previous.generation,
                    "removed": removed,
                },
            )
            if stable_id is not None:
                return self._implementation_claim(request, previous, export, stable_id)[
                    0
                ], export
            return self._claim(request, previous), export
