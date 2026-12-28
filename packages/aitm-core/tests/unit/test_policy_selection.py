"""Ordered, fail-closed selection against one immutable tree."""

import tomllib
from hashlib import sha256
from pathlib import Path

import pytest

from aitm_core.config import CONFIG_PATH, PolicyUnavailable, select_config
from tests.support.c07 import settings_at

DEFAULT = "aitm.default.toml"
USER = "aitm.user.toml"
VALID = settings_at("a" * 40).encode()


class Repo:
    def __init__(self, entries):
        self.entries = entries
        self.calls = []

    def has_tree_entry(self, tree, path):
        assert tree == "tree"
        self.calls.append(("probe", path))
        return path in self.entries

    def has_regular_blob(self, tree, path):
        assert tree == "tree"
        self.calls.append(("mode", path))
        return isinstance(self.entries[path], bytes)

    def read_blobs(self, tree, paths):
        (path,) = paths
        assert tree == "tree" and self.calls[-1] == ("mode", path)
        self.calls.append(("read", path))
        return {path: self.entries[path]}


@pytest.mark.parametrize(
    "entries,expected",
    [
        ({}, None),
        ({CONFIG_PATH: VALID}, CONFIG_PATH),
        ({USER: VALID}, USER),
        ({DEFAULT: VALID}, DEFAULT),
        ({DEFAULT: VALID, CONFIG_PATH: b"broken"}, DEFAULT),
        ({USER: VALID, DEFAULT: b"broken", CONFIG_PATH: b"broken"}, USER),
    ],
)
def test_order(entries, expected):
    repo = Repo(entries)
    chosen = select_config(repo, "tree")
    if expected is None:
        assert chosen is None
        return
    assert chosen.path == expected and chosen.content == VALID
    assert chosen.blob_digest == sha256(VALID).hexdigest()
    assert (
        chosen.absent
        == (USER, DEFAULT, CONFIG_PATH)[: (USER, DEFAULT, CONFIG_PATH).index(expected)]
    )
    assert [p for op, p in repo.calls if op == "read"] == [expected]


@pytest.mark.parametrize(
    "broken", ["symlink", "directory", "gitlink", b"[", b"", b"[store]", b"\xff"]
)
@pytest.mark.parametrize("path", [DEFAULT, USER])
def test_no_fallback(path, broken):
    repo = Repo({CONFIG_PATH: VALID, DEFAULT: VALID, path: broken})
    with pytest.raises(PolicyUnavailable):
        select_config(repo, "tree")
    assert all(p == path for op, p in repo.calls if op == "read")


def test_same_blob_new_source_and_shadow():
    legacy, default, user = (
        select_config(Repo({name: VALID}), "tree")
        for name in (CONFIG_PATH, DEFAULT, USER)
    )
    assert legacy.digest == sha256(VALID).hexdigest()
    assert len({legacy.digest, default.digest, user.digest}) == 3
    assert select_config(Repo({USER: VALID, DEFAULT: b"invalid"}), "tree") == user
    alternate = VALID.replace(b"idle_gap_minutes = 15", b"idle_gap_minutes = 30")
    assert alternate != VALID
    assert (
        select_config(Repo({USER: alternate, DEFAULT: VALID}), "tree").content
        == alternate
    )


def test_both_profiles():
    root = Path(__file__).resolve().parents[4]
    configs = {name: (root / name).read_bytes() for name in (DEFAULT, USER)}
    assert configs[DEFAULT] != configs[USER]
    import json

    default = tomllib.loads(configs[DEFAULT].decode())
    user = tomllib.loads(configs[USER].decode())
    record = json.loads((root / "aitm-history-approval.json").read_bytes())
    legacy = user["store"].pop("legacy_root")
    assert legacy["root_commit"] == default["store"]["root_commit"] == record["root"]
    assert legacy["approved_tip"] == record["tip"]
    assert legacy["adapter_version"] == record["adapter"]
    assert record["pin"] in legacy["allowed_deviations"]
    assert user["store"].pop("trunk") == "origin/" + default["store"].pop("trunk")
    assert user == default
    assert select_config(Repo(configs), "tree").path == USER
    del configs[USER]
    assert select_config(Repo(configs), "tree").path == DEFAULT
    workflow = tomllib.loads((root / "aitm-workflow.toml").read_text())
    from aitm_core.machine.housekeeping import CHECKS

    (done,) = [s for s in workflow["states"] if s["id"] == "done"]
    assert len(CHECKS) == 14 and set(CHECKS) <= set(done["onEnter"])


def test_terminal_audit_requires_exact_operation_and_readback():
    from dataclasses import replace
    from types import SimpleNamespace as NS

    from aitm_core.housekeeping.model import Observation
    from aitm_core.machine.actions import terminal_audit

    from .test_housekeeping_rules import S

    scope = replace(S, mode="hosted", outcome="delivered")
    provider = NS(
        observe=lambda s, t: Observation(True, "v"), drift_decisions=lambda scope: ()
    )
    reader = NS(
        housekeeping_audit=lambda n: (scope, provider),
        published_manifest=lambda s, op: op == "exact",
    )
    assert terminal_audit(reader, scope.story, scope.installation, scope.repo, "exact")
    assert not terminal_audit(
        reader, scope.story, scope.installation, scope.repo, "wrong"
    )
    provider.observe = lambda s, t: Observation(False, "v")
    assert not terminal_audit(
        reader, scope.story, scope.installation, scope.repo, "exact"
    )


def test_historical_state_projection():
    from aitm_core.machine.profile import WorkflowProfile
    from aitm_core.migration.apply import _state

    root = Path(__file__).resolve().parents[4]
    data = tomllib.loads((root / "aitm-workflow.toml").read_text())
    data["source"] = dict(
        revision="a" * 40, tree="b" * 40, path="aitm-workflow.toml", digest="c" * 64
    )
    profile = WorkflowProfile.model_validate(data)
    assert _state("test", profile).state_id == "dev"
    with pytest.raises(ValueError):
        _state("blocked", profile)
    with pytest.raises(ValueError):
        _state("test", profile.model_copy(update={"id": "other"}))


@pytest.mark.parametrize("name", [USER, DEFAULT])
def test_prepare_uses_admitted_tree(monkeypatch, name):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS

    import aitm_core.migration.prepare as prep

    repo = Repo({name: VALID})
    repo.ref = "refs/heads/records"
    tip, code = "b" * 40, "c" * 40
    repo.validate_ref_name = lambda name: None
    repo.require_direct_ref = lambda ref: tip if ref == repo.ref else code
    repo.commit_tree_oid = lambda oid: "tree"
    repo.is_commit = lambda oid: oid == code
    repo.is_ancestor = lambda a, b: a == b == code
    monkeypatch.setattr(prep, "state_directory", lambda _: Path("state"))
    monkeypatch.setattr(prep, "adoption_installation", lambda _: None)
    monkeypatch.setattr(prep, "inventory_v0", lambda *a, **k: NS(legacy_root="a" * 40))

    def read(p):
        assert p != Path("shadow")
        raise FileNotFoundError

    monkeypatch.setattr(
        prep, "STATE_FILESYSTEM", NS(lock=lambda _: nullcontext(), read=read)
    )

    def prepared(*a, **kwargs):
        assert kwargs["configuration"].store.uuid == "fixture-store"
        raise RuntimeError("selected")

    monkeypatch.setattr(prep, "prepare_adoption", prepared)

    def run():
        prep.prepare_repository_adoption(
            repo, tip, code_ref="refs/heads/trunk", template_path=Path("shadow")
        )

    with pytest.raises(RuntimeError, match="selected"):
        run()
    assert ("read", name) in repo.calls
    repo.calls.clear()
    repo.is_ancestor = lambda *_: False
    with pytest.raises(prep.AdoptionConflict):
        run()
    assert not repo.calls
