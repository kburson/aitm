Fresh formal independent cross-provider PR review of Codex-authored kburson/aitm #1483 UTC 2026-12-28T15:22:06Z. Review exact full patch against trunk 7deb6c16ecb7cbc090683672e27a5110a298f3f1 head 3a38490abe98aeb313f8a4b845ed01478f75f971 tree fba931b88a35bf0aac38b5d4177b3717ae8f326a for correctness, regressions, test quality, and compliance. No tools, delegation, web, edits or integrations. Keep it simple. Scope: #1481 batch legacy planning parent reads preserving checks and fallback, #1482 use the current same binding after sync for first Review, retaining stale and missing evidence refusals. Disconnected proof only. No activation. Owner wants minimal changes.
# #1455 disconnected proof

**Disconnected rerun passed on the locally installed fixes.** 28 December 2026, 14:41:56–15:02:14 UTC including recovery and repeats. Branch `story-1481-1482` at 3a38490ab, based on 7deb6c16e. All 328 installed Python modules matched the build source.

- #1481 from #1478 published a draft against the 5,522-commit copy in 3m51s. Both refs ad8d9f4. Setup took 1m03s separately.
- #1482 from #1479 moved the child from Dev to Review on the first attempt in 1m50s. The two path revisions changed during sync with identical content. All 19 Blocked-By tests passed. Verified delivery of cefec159 at 2af11473 on file Git.
- #1480 is closed. Separate pickup from the provisioned bootstrap fixture reached Dev at 188852a in 3m22s. The test verifier refused a wrong draft branch.
- Child 900002 recovered after interruption following two writes. Parent 900001 refused missing and stale child proof with no writes, then closed on valid proof. Independent readback verified Done, Closed, 14 checks, six writes, one audit commit each (a3e17288 and 9ea5d463), zero pending. Repeating both signoffs left the full simulated provider data and planning tip unchanged.
- 5,371 Core unit tests and 781 GitHub adapter tests passed.

These were separate disconnected fixtures using file Git, a simulated host and replayed review inputs. No automatic runtime discovery, live activation or real feature delivery claimed. Both bug fixes are local and await review and merge.

Local evidence includes [draft result](draft/new.json), [bootstrap pickup](pickup/valid.log), [first promotion](promote.log), [delivery](verified.log), [recovery](leaf-run.log), [parent controls](pa-run.log) and [independent readback after repeats](after-repeat.log).
{
  "status": "pass",
  "base": "7deb6c16ecb7cbc090683672e27a5110a298f3f1",
  "head": "3a38490abe98aeb313f8a4b845ed01478f75f971",
  "tree": "fba931b88a35bf0aac38b5d4177b3717ae8f326a",
  "run_id": 52321685528,
  "coverage": {
    "helpers": {
      "covered_lines": 1330,
      "num_statements": 1412
    },
    "product": {
      "covered_lines": 23260,
      "num_statements": 24435
    }
  }
}
Full candidate diff
diff --git a/packages/aitm-core/src/aitm_core/store/validation.py b/packages/aitm-core/src/aitm_core/store/validation.py
index b73e95773..f7d2499cb 100644
--- a/packages/aitm-core/src/aitm_core/store/validation.py
+++ b/packages/aitm-core/src/aitm_core/store/validation.py
@@ -588,14 +588,23 @@ def _walk_legacy(
             revision,
             "legacy-planning-root-or-tip-mismatch",
         )
-    for previous, (commit, *parents) in zip(approved, approved[1:], strict=False):
-        if not _exact_parent(repository, commit, parents, previous[0]):
+    previous = anchor.root_commit
+    for (commit, *parents), observed in _history_observations(
+        repository, approved[1:], batch_size=512
+    ):
+        raw = (
+            observed[1]
+            if observed is not None
+            else repository.commit_header_parents(commit)
+        )
+        if parents != [previous] or raw != (previous,):
             return ValidationReport(
                 LocalOutcome.INTEGRITY_ERROR,
                 revision,
                 "legacy-planning-history-must-be-linear",
                 first_invalid=commit,
             )
+        previous = commit
     for observed, expected in zip(history, approved, strict=False):
         if observed != expected:
             return ValidationReport(
@@ -638,13 +647,13 @@ def _walk_legacy(
 
 
 def _history_observations(
-    repository: Repository, history: list[list[str]]
+    repository: Repository, history: list[list[str]], *, batch_size: int = 16
 ) -> Iterator[tuple[list[str], tuple[Snapshot, tuple[str, ...]] | None]]:
     read_group = getattr(repository, "read_history_commits", None)
     if read_group is None:
         yield from ((row, None) for row in history)
         return
-    for group in batched(history, 16):
+    for group in batched(history, batch_size):
         observations = read_group(tuple(row[0] for row in group))
         if observations is None:
             yield from ((row, None) for row in group)
diff --git a/packages/aitm-core/tests/unit/test_planning_history.py b/packages/aitm-core/tests/unit/test_planning_history.py
index 77044acbf..5a9aad635 100644
--- a/packages/aitm-core/tests/unit/test_planning_history.py
+++ b/packages/aitm-core/tests/unit/test_planning_history.py
@@ -573,3 +573,30 @@ def test_failed_batch_preserves_single_read_error_order(
             later.revision,
             "git cat-file failed: unreadable later commit",
         )
+
+
+@pytest.mark.parametrize("wrong_parent", [False, True])
+def test_legacy_history_checks_batched_headers(history, monkeypatch, wrong_parent):
+    repo, anchor = history
+    first = repo.create_commit(repo.root, {}, "first")
+    tip = repo.create_commit(first, {}, "approved")
+    legacy = SimpleNamespace(root_commit=anchor.root_commit, approved_tip=tip.revision)
+    monkeypatch.setattr(repo, "read_commit_message", lambda _: "legacy")
+    monkeypatch.setattr(
+        "aitm_core.migration.apply.configured_legacy_root", lambda *_: legacy
+    )
+    groups = []
+
+    def read_group(revisions):
+        groups.append(revisions)
+        parent = anchor.root_commit if wrong_parent else first.revision
+        return ((first, (anchor.root_commit,)), (tip, (parent,)))
+
+    monkeypatch.setattr(repo, "read_history_commits", read_group, raising=False)
+    report = validate_history(anchor, tip.revision, repository=repo)
+    assert groups == [(first.revision, tip.revision)]
+    if wrong_parent:
+        assert report.first_invalid == tip.revision
+        assert report.reason == "legacy-planning-history-must-be-linear"
+    else:
+        assert report.reason == "legacy-planning-cutover-required"
diff --git a/packages/aitm-github/src/aitm_github/connection_session.py b/packages/aitm-github/src/aitm_github/connection_session.py
index 4fb900d91..b9e2eea33 100644
--- a/packages/aitm-github/src/aitm_github/connection_session.py
+++ b/packages/aitm-github/src/aitm_github/connection_session.py
@@ -373,11 +373,19 @@ class Session:
             raw = read_retained_capture(
                 self.repo, run, story=self.story, policy=self.policy.source.digest
             )
+            # Transition sync can refresh path revisions after the session opens.
+            current = Workspace(self.anchor).require(
+                self.lease.scope,
+                self.lease.identity,
+                self.lease.generation,
+                self.lease.session,
+            )
             require(
-                bool(raw)
+                current.attempt == self.lease.attempt
+                and bool(raw)
                 and manifest_applicable(
                     self.anchor,
-                    self.lease,
+                    current,
                     self.policy,
                     CaptureManifest.model_validate_json(raw),
                 )
diff --git a/packages/aitm-github/tests/test_connection_session.py b/packages/aitm-github/tests/test_connection_session.py
index 86b28a23f..5a77dd8d0 100644
--- a/packages/aitm-github/tests/test_connection_session.py
+++ b/packages/aitm-github/tests/test_connection_session.py
@@ -246,3 +246,42 @@ def test_batch_refuses_changed_policy_before_send(monkeypatch, tmp_path):
         with pytest.raises(Hold):
             mounted.close.batch.send("POST", "graphql", {})
         assert len(op.writes) == 2
+
+
+@pytest.mark.parametrize("attempt", ["original", "replaced"])
+def test_candidate_uses_synced_binding_for_same_attempt(monkeypatch, attempt):
+    from aitm_github import connection_session as module
+
+    session, scope, _ = fixture(monkeypatch, "promote")
+    lease = session.lease
+    lease.scope = module.StoryRef(story=scope.story)
+    lease.attempt = "original"
+    current = NS(**{**vars(lease), "attempt": attempt, "paths": ("synced",)})
+
+    def reload(scope, identity, generation, session):
+        assert (scope, identity, generation, session) == (
+            lease.scope,
+            lease.identity,
+            lease.generation,
+            lease.session,
+        )
+        return current
+
+    monkeypatch.setattr(module, "Workspace", lambda _: NS(require=reload))
+    session.repo.tip = lambda: NS(tree="tree")
+    session.repo.read_blobs = lambda tree, paths: {paths[0]: b""}
+    state = NS(domains={"lifecycle": NS(relationships=NS(children=[]))})
+    monkeypatch.setattr(module, "fold", lambda *_: state)
+    active = NS(binding=lease.identity, generation=lease.generation, started=lease)
+    monkeypatch.setattr(module, "current_attempt", lambda _: active)
+    run = NS(phase="finished", outcome="passed", proof=True, candidate="candidate")
+    monkeypatch.setattr(module, "latest_managed_pre_push", lambda _: run)
+    monkeypatch.setattr(module, "read_retained_capture", lambda *a, **kw: b"{}")
+    monkeypatch.setattr(module, "CaptureManifest", NS(model_validate_json=lambda x: x))
+    monkeypatch.setattr(module, "manifest_applicable", lambda a, b, p, m: b is current)
+    local = session.candidate_ports().candidate_verification.local
+    if attempt == "original":
+        assert local(run).outcome == "passed"
+    else:
+        with pytest.raises(Hold):
+            local(run)
Supporting context from exact candidate
        )
    anchor_root = repository._oid(anchor.root_commit)
    code = (
        repository.resolve_commit_ref(anchor.code_default_ref)
        if admitted_code is None
        else repository._oid(admitted_code)
    )
    if repository.has_common_ancestor(revision, code):
        return ValidationReport(LocalOutcome.INTEGRITY_ERROR, revision, "code-ancestry")

    history = repository.history_with_parents(revision)
    if (
        prefix is not None
        and candidate is not None
        and code == prefix.code
        and len(history) == len(prefix.history) + 1
        and history[:-1] == prefix.history
        and history[-1] == [revision, prefix.tip.revision]
        and _proved_candidate(repository, candidate)
    ):
        return _walk_v1(
            anchor,
            revision,
            repository,
            prefix.tip,
            prefix.entries,
            history[-1:],
            forward_repair_verifier,
        )
    if (
        not history
        or history[0] != [anchor_root]
        or repository.commit_header_parents(anchor_root)
    ):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR, revision, "planning-root-mismatch"
        )
    root = repository.read_tree(anchor_root)
    if _entries(repository, root):
        native_error = "nonempty-planning-root"
    elif _ROOT_MARKER not in repository.read_commit_message(root.revision).splitlines():
        native_error = "planning-root-marker-missing"
    else:

        def accept(tip: Snapshot, entries: dict[str, _Entry]) -> None:
            if accept_prefix is not None:
                accept_prefix(_NativePrefix(tip, entries, history, code))

        return _walk_v1(
            anchor,
            revision,
            repository,
            root,
            {},
            history[1:],
            forward_repair_verifier,
            accept_prefix=accept if accept_prefix is not None else None,
        )
    return _walk_legacy(
        anchor,
        revision,
        code,
        repository,
        history,
        native_error,
        forward_repair_verifier,
    )


def _exact_parent(
    repository: Repository, commit: str, parents: list[str], expected: str
) -> bool:
    return parents == [expected] and repository.commit_header_parents(commit) == (
        expected,
    )


def _walk_legacy(
    anchor: StoreAnchor,
    revision: str,
    code: str,
    repository: Repository,
    history: list[list[str]],
    native_error: str,
    forward_repair_verifier: ForwardRepairVerifier | None,
) -> ValidationReport:
    from aitm_core.migration.apply import (
        configured_legacy_root,
        validate_cutover_snapshot,
    )

    legacy = configured_legacy_root(repository, anchor, code)
    if legacy is None:
        return ValidationReport(LocalOutcome.INTEGRITY_ERROR, revision, native_error)

    approved_tip = repository._oid(legacy.approved_tip)
    approved = repository.history_with_parents(approved_tip)
    if (
        not approved
        or approved[0] != [anchor.root_commit]
        or approved[0] != [legacy.root_commit]
        or approved[-1][0] != approved_tip
    ):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR,
            revision,
            "legacy-planning-root-or-tip-mismatch",
        )
    previous = anchor.root_commit
    for (commit, *parents), observed in _history_observations(
        repository, approved[1:], batch_size=512
    ):
        raw = (
            observed[1]
            if observed is not None
            else repository.commit_header_parents(commit)
        )
        if parents != [previous] or raw != (previous,):
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "legacy-planning-history-must-be-linear",
                first_invalid=commit,
            )
        previous = commit
    for observed, expected in zip(history, approved, strict=False):
        if observed != expected:
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "legacy-planning-prefix-mismatch",
                first_invalid=observed[0],
            )
    if len(history) <= len(approved):
        return ValidationReport(
            LocalOutcome.UNAVAILABLE, revision, "legacy-planning-cutover-required"
        )
    (commit, *parents), *following = history[len(approved) :]
    if not _exact_parent(repository, commit, parents, approved_tip):
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR,
            revision,
            "migration-cutover-must-follow-approved-tip",
            first_invalid=commit,
        )
    try:
        before = repository.read_tree(approved_tip)
        candidate = repository.read_tree(commit)
        tree = _entries(repository, candidate)
        _check_tree(repository, anchor, before, candidate, {}, tree, cutover=True)
        validate_cutover_snapshot(repository, anchor, code, approved_tip, candidate)
    except ValueError as error:
        return ValidationReport(
            LocalOutcome.INTEGRITY_ERROR, revision, str(error), first_invalid=commit
        )
    return _walk_v1(
        anchor,
        revision,
        repository,
        candidate,
        tree,
        following,
        forward_repair_verifier,
    )


def _history_observations(
    repository: Repository, history: list[list[str]], *, batch_size: int = 16
) -> Iterator[tuple[list[str], tuple[Snapshot, tuple[str, ...]] | None]]:
    read_group = getattr(repository, "read_history_commits", None)
    if read_group is None:
        yield from ((row, None) for row in history)
        return
    for group in batched(history, batch_size):
        observations = read_group(tuple(row[0] for row in group))
        if observations is None:
            yield from ((row, None) for row in group)
        else:
            yield from zip(group, observations, strict=True)


def _walk_v1(
    anchor: StoreAnchor,
    revision: str,
    repository: Repository,
    initial: Snapshot,
    entries: dict[str, _Entry],
    history: list[list[str]],
    forward_repair_verifier: ForwardRepairVerifier | None,
    *,
    accept_prefix: Callable[[Snapshot, dict[str, _Entry]], None] | None = None,
) -> ValidationReport:
    previous = valid = initial
    last_tree = valid_tree = entries
    first_invalid = reason = None
    repair_refused = False
    repaired = False
    for (commit, *parents), observed in _history_observations(repository, history):
        if parents == [previous.revision]:
            raw_parents = (
                observed[1]
                if observed is not None
                else repository.commit_header_parents(commit)
            )
        else:
            raw_parents = ()
        if raw_parents != (previous.revision,):
            return ValidationReport(
                LocalOutcome.INTEGRITY_ERROR,
                revision,
                "planning-history-must-be-linear",
                valid.revision,
                commit,
            )
        candidate = (
            observed[0] if observed is not None else repository.read_tree(commit)
        )
        tree = _entries(repository, candidate)
        added_repair = any(
            path.startswith(".aitm/repairs/") and last_tree.get(path) != entry
            for path, entry in tree.items()
        )
        if first_invalid is not None:
    def commit_header_parents(self, revision: str) -> tuple[str, ...]:
        """Read parent identities from the native commit header."""
        return _commit_parents(self._git("cat-file", "commit", self._oid(revision)))

    def read_history_commits(
        self, revisions: Sequence[str]
    ) -> tuple[tuple[Snapshot, tuple[str, ...]], ...] | None:
        """Read pinned commit headers and tree identities, or request individual reads."""
        if type(self) is not Repository:
            return None
        try:
            commits = tuple(self._oid(revision) for revision in revisions)
            requests = "".join(
                f"contents {revision}\ninfo {revision}^{{tree}}\n"
                for revision in commits
            )
            response = BytesIO(
                self._git(
                    "--no-lazy-fetch",
                    "cat-file",
                    "--batch-command",
                    data=requests.encode("ascii"),
                )
            )
            observations = []
            for revision in commits:
                header = response.readline().split()
                if len(header) != 3 or header[:2] != [
                    revision.encode("ascii"),
                    b"commit",
                ]:
                    return None
                size = int(header[2])
                if size < 0 or size >= len(response.getbuffer()) - response.tell():
                    return None
                raw = response.read(size)
                if len(raw) != size or response.read(1) != b"\n":
                    return None

                tree_header = response.readline()
                metadata = tree_header.split()
                if (
                    not tree_header.endswith(b"\n")
                    or len(metadata) != 3
                    or metadata[1] != b"tree"
                    or int(metadata[2]) < 0
                    or raw.partition(b"\n")[0] != b"tree " + metadata[0]
                ):
                    return None
                tree = self._oid(metadata[0].decode("ascii"))
                observations.append(
                    (Snapshot(self.identity, revision, tree), _commit_parents(raw))
                )
            if response.read(1):
                return None
            return tuple(observations)
        except (GitCommandError, OSError, ValueError):
            return None

    def has_complete_history_objects(self, revision: str) -> bool:
        """Prove object presence locally without commit-graph or promisor shortcuts."""
        result = self._run(
            "--no-lazy-fetch",
def _pin(workspace: Workspace, binding: Binding, paths: Iterable[str]) -> Binding:
    current = workspace.repo.tip()
    paths = set(paths)
    data = workspace.repo.read_blobs(current.tree, tuple(sorted(paths)))
    updated = tuple(
        item.model_copy(
            update={"digest": digest(data[item.path]), "revision": current.revision}
        )
        if item.path in paths
        and workspace.filesystem.read(Path(binding.worktree), item.path)
        == data[item.path]
        else item
        for item in binding.paths
    )
    value = binding.model_copy(update={"paths": updated})
    workspace.persist(value)
    return value

    if not writes:
        updated = _pin(workspace, binding, paths)
        return SyncResult(
            CommandResult(
                operation_id=identity,
                local=LocalOutcome.COMPLETED,
                evidence=(*evidence, "No selected authored changes."),
            ),
            updated,
        )
    if isinstance(binding.scope, StoryRef):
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
def _source(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    deliverable: DeliverableArtifact | None = None,
) -> SourceSnapshot:
    repo = installation.repository
    purpose = (
        BindingPurpose.IMPLEMENTATION
        if deliverable is None
        else BindingPurpose.DELIVERABLE
    )
    if (
        binding.purpose != purpose
        or not isinstance(binding.scope, StoryRef)
        or binding.source is None
        or (binding.branch is None) != (deliverable is not None)
        or binding.attempt is None
        or Workspace(installation).require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        != binding
    ):
        raise CaptureUnavailable(
            f"Capture requires the exact current {purpose} binding."
        )
    code_ref = installation.validated_code_ref or installation.store.code_default_ref
    if _direct_ref(repo, code_ref) != policy.revision:
        raise CaptureUnavailable("The committed capture policy is stale.")
    admitted = RefObservation(
        ref=installation.code_remote_ref or installation.store.code_default_ref,
        remote=installation.code_remote,
        observed_commit=policy.revision,
    )
    if (
        resolve_policy(installation, RefreshResult(local=admitted)) != policy
        or policy.writes_fenced

def _manifest_source(installation, binding, policy, manifest):
    if manifest.recovery is not None:
        return recovery_material(installation, binding, policy)[0]
    return _observed_source(installation, binding, policy, manifest.deliverable)


def manifest_applicable(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    manifest: CaptureManifest,
) -> bool:
    """Recheck retained manifest coordinates and all live inputs without an export."""
    try:
        source = _manifest_source(installation, binding, policy, manifest)
        return _manifest_matches(
            installation, binding, policy, manifest, manifest.output_roots, source
        )
    except (OSError, GitCommandError, ValueError):
        return False

    def __init__(self, op, action):
        self.route = op.route
        self.mode = action["mode"]
        self.story = action["story"]
        self.action = action
        self.close = None
        s = op.schedule
        require(
            s.leaf is not None
            and positive(self.story)
            and self.story in (s.parent, s.leaf)
        )
        self.anchor, self.policy = op.local.resolve()
        self.repo = self.anchor.repository
        if self.mode in ("signoff", "audit"):
            scope = Scope(**action["scope"])
            require(
                scope.story == self.story
                and scope.kind == ("epic" if self.story == s.parent else "story")
            )
            board = Board(self.route, self.story, action["issue"])
            batch = None
            if self.mode == "signoff" and getattr(op, "signoff", False):
                require(not s.effects)
                pending = (
                    state_directory(self.repo)
                    / "signoff"
                    / (digest(s.operation) + ".json")
                )

                def before_write():
                    self.require_mounted()
                    require(self.matches(*op.local.resolve()))

                def send(method, path, body):
                    self.require_mounted()
                    op.local.primary.request(
                        self.route.actor, method, path, body, gate=before_write
                    )

                batch = SignoffBatch(
                    board, scope, action["previous"], action["terminal"], pending, send
                )
            self.close = Close(
                board,
                scope,
                Native(self, scope),
                action["previous"],
                action["terminal"],
                batch,
            )
        else:
            require(
                self.story == s.leaf
                and self.mode in ("pickup", "test", "promote", "review.pass", "deliver")
            )
        if self.mode != "audit":
            self.lease = Workspace(self.anchor).lookup(StoryRef(story=self.story))
            require(
                self.lease.active
                and (self.lease.identity, self.lease.generation, self.lease.session)
                == (action["binding"], action["generation"], action["session"])
            )
            if self.close:
                require(self.close.scope.generation == self.lease.generation)
        self.route.check()
        require(
            self.route.read(("phase", op.pin, s.basis, self.story, self.mode)) is True
        )

    def authenticated(self):
        self.route.active()
        # Batch reads share the invocation snapshot. Each send checks live policy.
        if self.close is not None and self.close.batch is not None:
            return True
        return self.matches(*self.route.operator.local.resolve())

    def matches(self, installation, policy):
        return (
            installation.store == self.anchor.store
            and self.route.destination.matches(installation)
            and policy.source == self.policy.source
            and policy.workflow.digest == self.policy.workflow.digest
            and policy.revision == self.policy.revision
        )

    def require_mounted(self):
        require(_session.get() is self and self.authenticated())

    def arguments(self):
        self.require_mounted()
        a = self.action
        n = str(self.story)
        if self.mode == "audit":
            return ["actions", "retry", n, self.route.operation, *a["action_args"]]
        flags = [
            "--binding",
            self.lease.identity,
            "--generation",
            str(self.lease.generation),
            "--session",
            self.lease.session,
        ]
        return pickup.Receipt(grant=grant, intent_digest=request.intent.digest)

    def candidate_ports(self):
        def hosted():
            self.require_mounted()
            row = self.route.read(
                ("candidate", self.story, self.lease.attempt, self.lease.generation)
            )
            require(positive(row["number"]) and row["passed"] is True)
            return HostedCandidate(
                self.anchor.code_repository,
                row["number"],
                self.route.destination.code_ref,
                row["base"],
                SourceSnapshot.model_validate(row["source"]),
                SourceSnapshot.model_validate(row["tested"]),
            )

        def execution(snapshot):
            path = story_event_path(self.story)
            data = self.repo.read_blobs(snapshot.tree, (path,))[path]
            state = fold(data.splitlines(keepends=True), core_reducers())
            attempt = current_attempt(state)
            require(
                attempt is not None
                and (attempt.binding, attempt.generation, attempt.started.attempt)
                == (self.lease.identity, self.lease.generation, self.lease.attempt)
            )
            run = latest_managed_pre_push(attempt)
            require(
                run is not None
                and run.phase == "finished"
                and run.outcome == "passed"
                and bool(run.proof)
            )
            raw = read_retained_capture(
                self.repo, run, story=self.story, policy=self.policy.source.digest
            )
            # Transition sync can refresh path revisions after the session opens.
            current = Workspace(self.anchor).require(
                self.lease.scope,
                self.lease.identity,
                self.lease.generation,
                self.lease.session,
            )
            require(
                current.attempt == self.lease.attempt
                and bool(raw)
                and manifest_applicable(
                    self.anchor,
                    current,
                    self.policy,
                    CaptureManifest.model_validate_json(raw),
                )
            )
            return run, not state.domains["lifecycle"].relationships.children

        def basis(call):
            run, ready = execution(call.snapshot)
            observed = hosted()
            require(run.candidate.source == observed.source)
            return VerificationBasis(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                "story-tagged",
                ready,
                observed,
            )

        def local(current):
            run, _ = execution(self.repo.tip())
            require(current.candidate == run.candidate)
            return LocalCandidateProof(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                run.outcome,
            )

        def observe(expected):
            actual = hosted()
            require(actual == expected)
            return actual, "passed"

        return ServicePorts(
            candidate_verification=CandidateVerification(basis, local, observe)
        )

from dataclasses import asdict
from types import SimpleNamespace as NS

import pytest
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
from aitm_core.providers.housekeeping import Hold
from test_configured import terminal

from aitm_github.adoption import authorized_session, runtime
from aitm_github.configured_close import Close
from aitm_github.connection_session import Session
from aitm_github.signoff_batch import SignoffBatch


def fixture(monkeypatch, mode="signoff"):
    scope, op, t = terminal()
    route = t.host.route
    anchor = op.installation()
    anchor.repository = NS(tip=lambda: NS(revision="tip"))
    anchor.code_remote = "origin"
    policy = NS(
        source=NS(digest=scope.policy),
        workflow=NS(digest=scope.workflow),
        revision="rev",
    )
    op.local = NS(resolve=lambda: (anchor, policy))
    op.route = route
    op.schedule = NS(parent=100, leaf=101, basis="tip")
    op.pin = "pin"
    get = op.get
    op.permit_phase = True

    def read(r):
        if r[0] == "phase":
            return op.permit_phase
        if r[0] == "native":
            return dict(accepted={"ledger": [1]}, observed={})
        if r[0] == "merge":
            return dict(merge="merge", review="xpr", ci="ci", result="4" * 40)
        return get(r)

    op.get = read
    lease = NS(
        identity="binding", generation=scope.generation, session="test", active=True
    )
    monkeypatch.setattr(
        "aitm_github.connection_session.Workspace", lambda _: NS(lookup=lambda _: lease)
    )
    action = dict(
        mode=mode,
        story=scope.story,
        binding="binding",
        generation=scope.generation,
        session="test",
        slots=[["onEnter", key] for key in CHECKS],
        scope=asdict(scope),
        issue="I",
        previous="d",
        terminal="z",
        review="accepted",
        base="1" * 40,
    )
    return Session(op, action), scope, op

State concise verdict ACCEPT or REVISE for exact trunk base 7deb6c16ecb7cbc090683672e27a5110a298f3f1 head 3a38490abe98aeb313f8a4b845ed01478f75f971 tree fba931b88a35bf0aac38b5d4177b3717ae8f326a. List blocking findings with file/line, IDs and concrete failure or explicitly none. Distinguish optional advice. Confirm END-1483. END-1483
