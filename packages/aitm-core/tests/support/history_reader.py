"""Seed anchored history and answer literal adapter requests for reads and repair."""

from dataclasses import dataclass, replace
from json import dumps
from subprocess import CompletedProcess

import pytest

from aitm_core.store.fetch import RefreshPolicy
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, configured_settings
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, installation
from tests.support.replay import ReplayRepository


class HistoryRepository(ReplayRepository):
    read_changed_path_records = Repository.read_changed_path_records
    read_ref_names = Repository.read_ref_names
    write_commit_with_parent = Repository.write_commit_with_parent

    def __init__(self, root):
        super().__init__(root)
        self.transport = []
        self.send_attempts = []
        self.stop_push = False

    def _run(self, *args, data=None):
        def reply(content=b"", *, status=0):
            return CompletedProcess(args, status, content, b"")

        match args:
            case ("ls-remote", "--refs", "--exit-code", "--", endpoint, ref):
                self.transport.append(("observe", endpoint, ref))
            case ("-c", "fetch.prune=false", *_) if "fetch" in args:
                self.transport.append(("fetch", args[-2], args[-1]))
            case ("push", "--porcelain", lease, "--", endpoint, update):
                self.transport.append(("push", endpoint, update))
                self.send_attempts.append((lease, update))
                if self.stop_push:
                    return reply(status=69)
            case (
                "diff-tree",
                "-r",
                "--no-renames",
                "--no-commit-id",
                "--name-only",
                "-z",
                before,
                after,
            ) | (
                "diff-tree",
                "-r",
                "--no-commit-id",
                "--name-only",
                "--no-renames",
                "-z",
                before,
                after,
            ):
                left = self.trees[self.read_tree(before).tree]
                right = self.trees[self.read_tree(after).tree]
                names = sorted(
                    path
                    for path in left.keys() | right.keys()
                    if left.get(path) != right.get(path)
                )
                return reply(b"".join(name.encode() + b"\0" for name in names))
            case ("commit-tree", tree, "-p", parent, "-m", message):
                previous = self.read_tree(parent)
                wanted = self.trees[tree]
                removed = dict.fromkeys(
                    self.trees[previous.tree].keys() - wanted.keys()
                )
                pending = self._commit(previous, {**removed, **wanted}, message)
                assert pending.tree == tree
                self.available.add(pending.revision)
                return reply((pending.revision + "\n").encode())
            case ("for-each-ref", "--format=%(refname)", prefix):
                return reply(
                    b"".join(
                        name.encode() + b"\n"
                        for name in sorted(self.refs)
                        if name == prefix or name.startswith(prefix + "/")
                    )
                )
        return super()._run(*args, data=data)


@dataclass
class HistoryTopology:
    repo: HistoryRepository
    policy: RefreshPolicy

    @property
    def local(self):
        return self.repo.root

    @property
    def shared(self):
        return self.repo.remotes[self.repo.routes[PLANNING_REMOTE]]

    def advance_planning(self, path, content):
        return self.repo.publish(PLANNING_REMOTE, PLANNING, {path: content})

    def writer(self):
        return self.repo.refs[PLANNING]

    def restart(self, directory, commands):
        repo = self.repo.restart(directory)
        commands.register(repo)
        anchor = replace(self.policy.installation, repository=repo)
        return HistoryTopology(repo, RefreshPolicy(anchor))


@pytest.fixture
def topology(tmp_path, replay_commands):
    repo = HistoryRepository(tmp_path / "writer")
    genesis = repo.genesis.revision
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": configured_settings(genesis).encode(), WORKFLOW: WORKFLOW_BYTES},
        "Trusted policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote(CODE_REMOTE, DEFAULT)
    repo.anchor_remote(PLANNING_REMOTE, PLANNING)
    base = installation(repo, genesis)
    anchor = replace(
        base,
        store=base.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    replay_commands.register(repo)
    return HistoryTopology(repo, RefreshPolicy(anchor))


def anchor_inputs(directory, installation):
    directory.mkdir(exist_ok=True)
    anchor = directory / "anchor.json"
    anchor.write_text(installation.store.model_dump_json())
    descriptor = directory / "installation.json"
    descriptor.write_text(
        dumps(
            {
                "code_repository": installation.code_repository,
                "planning_repository": installation.planning_repository,
                "bootstrap_source": installation.bootstrap_source,
                "issuer": installation.issuer.model_dump(),
                "code_remote": installation.code_remote,
                "code_remote_ref": installation.code_remote_ref,
            }
        )
    )
    return ("--anchor", str(anchor), "--installation", str(descriptor))
