"""Exercise installed scoped sync against fake Git and workspace ports."""

import json
from pathlib import Path

from aitm_core.services import ServicePorts
from aitm_core.store import workspace as workspace_store
from aitm_core.store.publication import Publisher
from aitm_core.store.workspace import BindingConflict
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import EVENTS, graduated

PLAN = ".aitm/stories/000/16/plan/current.md"
ATTACHMENT = ".aitm/stories/000/16/attachments/note.txt"


class MemoryWorkspaceFilesystem:
    def __init__(self):
        self.files = {}

    def read(self, root, path):
        return self.files.get((root, path))

    def has_entry(self, root, path):
        return (root, path) in self.files

    def read_stable(self, root, path):
        if (root, path) not in self.files:
            raise FileNotFoundError(path)
        return self.files[root, path], False

    def materialize(self, root, path, data, mode=0o644, *, observed=None):
        current = self.read(root, path)
        if current != data and current != observed:
            raise BindingConflict(f"Existing workspace bytes differ at {path}.")
        self.files[root, path] = data

    def list_files(self, root, prefix):
        return tuple(
            sorted(
                path
                for candidate, path in self.files
                if candidate == root and path.startswith(prefix + "/")
            )
        )

    def replace(self, path, data):
        self.files[path.parent, path.name] = data


def test_sync_and_reconcile(publication_workspace, monkeypatch):
    filesystem = MemoryWorkspaceFilesystem()
    monkeypatch.setattr(workspace_store, "_WORKSPACE_FILESYSTEM", filesystem)
    workspace = publication_workspace(
        {
            EVENTS: graduated(),
            PLAN: b"Shared plan\n",
            ATTACHMENT: b"Original attachment\n",
        }
    )
    repo, installation, cli = workspace.repo, workspace.installation, workspace.cli
    binding_state = workspace_store.state_directory(repo) / "bindings"
    atomic_write = workspace_store._atomic_write

    def retain_local_state(path, value):
        if path.parent == binding_state:
            atomic_write(path, value, filesystem=filesystem)
        else:
            atomic_write(path, value)

    monkeypatch.setattr(workspace_store, "_atomic_write", retain_local_state)
    local = repo.root
    bound = cli(
        local, "bind", "16", "--session", "writer", "--path", PLAN, "--path", ATTACHMENT
    )
    assert bound["local"] == "completed", bound
    lease = json.loads(bound["evidence"][0])
    assert {item["path"] for item in lease["paths"]} == {PLAN, ATTACHMENT}
    assert filesystem.read(local, PLAN) == b"Shared plan\n"
    options = (
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "writer",
    )
    filesystem.files[local, PLAN] = b"First authored edit\n"
    filesystem.files[local, ".aitm/stories/000/16/story.md"] = (
        b"Scratch generated edit\n"
    )
    refused = cli(local, "sync", *options, "--path", EVENTS)
    assert refused["local"] == "integrity-error", refused
    result = cli(local, "sync", *options, "--push", "--path", PLAN)
    assert result["publication"] == "verified", result
    assert any("Ignored unbound workspace path" in line for line in result["evidence"])
    assert repo.read_blobs(repo.tip().tree, (PLAN, EVENTS, ATTACHMENT)) == {
        PLAN: b"First authored edit\n",
        EVENTS: graduated(),
        ATTACHMENT: b"Original attachment\n",
    }

    del filesystem.files[local, ATTACHMENT]
    failed = cli(local, "unbind", *options)
    assert failed["local"] == "refused", failed
    deleted = cli(local, "sync", *options, "--delete", ATTACHMENT)
    assert deleted["publication"] == "verified", deleted
    assert repo.read_blobs(repo.tip().tree, (ATTACHMENT,))[ATTACHMENT] is None

    remote_tip = repo.create_commit(repo.shared, {PLAN: b"Rival plan\n"}, "rival")

    def advance_rival(_candidate, expected):
        assert repo.shared.revision == expected
        assert repo.parent(remote_tip) == expected
        repo.shared = remote_tip

    repo.before_send = advance_rival
    prior_pushes = len(repo.pushes)
    filesystem.files[local, PLAN] = b"Local competing plan\n"
    contested = cli(local, "sync", *options, "--push", "--path", PLAN)
    assert contested["publication"] == "pending", contested
    assert contested["recovery"]
    retained = repo.outbound[contested["recovery"]]
    assert repo.shared == remote_tip
    assert len(repo.pushes) == prior_pushes + 1
    assert repo.pushes[-1] == (retained, repo.parent(remote_tip), False)
    reconcile_args = (
        "--reconcile",
        contested["operation_id"],
        "--retained",
        retained,
        "--expected-shared",
        remote_tip.revision,
        "--path",
        PLAN,
    )
    inspect = cli(local, "sync", *options, "--reconcile", contested["operation_id"])
    assert inspect["local"] == "conflict", inspect
    copies = Path(inspect["recovery"])
    assert filesystem.read(copies, f"local/{PLAN}") == b"Local competing plan\n"
    assert filesystem.read(copies, f"shared/{PLAN}") == b"Rival plan\n"

    refused_deletion = cli(
        local, "sync", *options, *reconcile_args, "--delete", PLAN, "--resolve"
    )
    assert refused_deletion["local"] == "conflict", refused_deletion
    assert repo.shared == remote_tip

    filesystem.files[local, PLAN] = b"Explicit merged plan\n"
    repo.lost_ack = True
    start = len(repo.transport)
    resolved = cli(local, "sync", *options, *reconcile_args, "--resolve")
    commands = repo.transport[start:]
    [(index, moved)] = [
        (index, revision)
        for index, (kind, revision) in enumerate(commands)
        if kind == "push"
    ]
    assert not repo.lost_ack
    assert repo.shared.revision == moved
    assert ("observe", moved) in commands[index + 1 :]
    assert resolved["publication"] == "verified", resolved
    assert resolved["operation_id"] != contested["operation_id"]
    assert repo.read_blobs(repo.tip().tree, (PLAN,))[PLAN] == b"Explicit merged plan\n"
    assert repo.outbound[contested["recovery"]] == retained
    assert (
        Publisher(installation).request(resolved["operation_id"]).owner.binding
        == lease["identity"]
    )

    repo.advance_shared(PLAN, b"New shared plan\n")
    filesystem.files[local, PLAN] = b"Changes based on prior plan\n"
    stale_base = cli(local, "unbind", *options)
    assert stale_base["local"] == "conflict", stale_base
    retained_bodies = Path(stale_base["recovery"])
    assert (
        filesystem.read(retained_bodies, f"local/{PLAN}")
        == b"Changes based on prior plan\n"
    )
    assert filesystem.read(retained_bodies, f"shared/{PLAN}") == b"New shared plan\n"
    filesystem.files[local, PLAN] = b"New shared plan\n"
    assert cli(local, "sync", *options)["local"] == "completed"

    from aitm_core.cli.sync import handle

    writes = len(repo.pushes)
    filesystem.files[local, PLAN] = b"One more edit\n"
    applied = handle(
        ("sync",),
        (*options, "--push", "--path", PLAN),
        ports=ServicePorts(action_retry=None),
    )
    assert applied.publication == "verified"
    assert len(repo.pushes) == writes + 1
    assert repo.pushes[-1][2] is True
    assert "action-retry" in applied.pending
    released = cli(local, "unbind", *options)
    assert released["local"] == "completed", released
    stale = cli(local, "sync", *options, "--path", PLAN)
    assert stale["local"] == "conflict", stale
    missing_coordinates = cli(local, "sync", "--entity", "entity-without-binding")
    assert missing_coordinates["local"] == "integrity-error", missing_coordinates
    assert missing_coordinates["evidence"] == [
        "Provide the binding identity, generation and session."
    ]
