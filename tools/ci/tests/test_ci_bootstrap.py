from base64 import b64encode
from hashlib import sha1, sha256
from types import SimpleNamespace

import pytest

from tools.ci.ci_bootstrap import (
    BootstrapError,
    ExactInputs,
    HistoricalBlobs,
    main,
    product_inventory,
    selection,
)
from tools.ci.path_map import GitTreeEntry

BASE = "1" * 40
HEAD = "2" * 40
TESTED = "3" * 40
TREE = "4" * 40
PATH_MAP = "tools/ci/path_map.json"
SELECTOR = "tools/ci/path_map.py"


class FakeGit:
    def __init__(self):
        self.commit = TESTED
        self.direct_parents = (BASE, HEAD)
        self.blobs = {}
        self.modes = {}
        self.files = {BASE: {}, TESTED: {}}

    def head(self):
        return self.commit

    def parents(self, revision):
        assert revision == TESTED
        return self.direct_parents

    def tree(self, revision):
        assert revision in self.files
        return TREE

    def add(self, revision, path, data, mode="100644"):
        oid = sha1(data).hexdigest()
        self.files[revision][path] = oid
        self.blobs[oid] = data
        self.modes[revision, path] = mode

    def entries(self, revision, *paths):
        return tuple(
            GitTreeEntry(
                path.encode(errors="surrogateescape"),
                self.modes[revision, path],
                "blob",
                oid,
            )
            for path, oid in self.files[revision].items()
            if not paths or any(path == p or path.startswith(p + "/") for p in paths)
        )

    def blob(self, oid):
        return self.blobs[oid]


def test_exact_inputs_require_checkout_merge_and_ordered_event_parents():
    git = FakeGit()
    inputs = ExactInputs(git, BASE, TESTED, HEAD)
    assert inputs.git.tree(inputs.base) == TREE
    git.direct_parents = HEAD, BASE
    with pytest.raises(BootstrapError, match="parent"):
        ExactInputs(git, BASE, TESTED, HEAD)
    git.commit = HEAD
    with pytest.raises(BootstrapError, match="checkout"):
        ExactInputs(git, BASE, TESTED, HEAD)


def test_selector_uses_exact_base_code_and_map_with_tested_git_data():
    git = FakeGit()
    git.add(
        BASE,
        SELECTOR,
        b"def select_candidate(base, pull, before, after, document):\n"
        b'    return {"mode": "checks", "tests": document["tests"], '
        b'"changed": sorted(set(after) - set(before)), "base": base, "pr": pull}\n',
    )
    git.add(BASE, PATH_MAP, b'{"schema":"aitm.path-map/v2","tests":["trusted"]}')
    git.add(TESTED, SELECTOR, b'raise AssertionError("candidate must not execute")')
    git.add(TESTED, PATH_MAP, b'{"tests":["candidate"]}')
    git.add(TESTED, "new.py", b"")
    assert selection(ExactInputs(git, BASE, TESTED, HEAD), 24) == {
        "mode": "checks",
        "tests": ["trusted"],
        "changed": ["new.py"],
        "base": BASE,
        "pr": 24,
    }


def test_legacy_selector_gets_both_paths_of_a_rename():
    git = FakeGit()
    git.add(BASE, SELECTOR, b'def select(paths, document): return {"paths": paths}')
    git.add(BASE, PATH_MAP, b'{"schema":"aitm.path-map/v1"}')
    git.add(BASE, "old.py", b"bytes")
    git.files[TESTED].update(git.files[BASE])
    git.modes.update({(TESTED, path): "100644" for path in git.files[TESTED]})
    del git.files[TESTED]["old.py"]
    git.add(TESTED, "new.py", b"bytes")
    assert selection(ExactInputs(git, BASE, TESTED, HEAD), 24) == {
        "paths": ["new.py", "old.py"],
    }


def test_legacy_selector_emits_its_full_format_for_an_opaque_path():
    git = FakeGit()
    git.add(
        BASE,
        SELECTOR,
        b"def select(paths, document):\n"
        b'    return {"mode": "full" if not paths else "checks", '
        b'"children": document["children"]}',
    )
    git.add(BASE, PATH_MAP, b'{"schema":"aitm.path-map/v1","children":{"fixture":[]}}')
    git.add(TESTED, "opaque-\udcff.py", b"bytes")
    assert selection(ExactInputs(git, BASE, TESTED, HEAD), 24) == {
        "mode": "full",
        "children": {"fixture": []},
    }


def test_partial_or_substituted_pinned_base_objects_fail_closed():
    git = FakeGit()
    inputs = ExactInputs(git, BASE, TESTED, HEAD)
    assert selection(inputs, 24)["source"] == "absent"
    git.add(BASE, PATH_MAP, b"{}")
    with pytest.raises(BootstrapError, match="incomplete"):
        selection(inputs, 24)
    git.add(BASE, SELECTOR, b"/candidate/selector.py", "120000")
    with pytest.raises(BootstrapError, match="regular"):
        selection(inputs, 24)


def test_product_inventory_uses_exact_commit_paths():
    git = FakeGit()
    git.add(TESTED, "packages/aitm-usage/src/aitm_usage/app.py", b"")
    git.add(TESTED, "packages/aitm-usage/src/aitm_usage/archive.txt", b"")
    git.add(TESTED, "packages/aitm-usage/src/other.py", b"")
    assert product_inventory(ExactInputs(git, None, TESTED, None)) == [
        "src/aitm_usage/app.py"
    ]


def test_historical_blobs_bind_route_and_both_digest_forms():
    data = b"observer"
    oid = sha1(b"blob 8\0" + data).hexdigest()
    digest = sha256(data).hexdigest()
    routes = []

    def rest(route, **kwargs):
        routes.append((route, kwargs))
        return (
            b'{"sha":"'
            + oid.encode()
            + b'","encoding":"base64","content":"'
            + (b64encode(data))
            + b'"}'
        )

    blobs = HistoricalBlobs(SimpleNamespace(rest=rest))
    assert blobs.read(oid, digest) == data
    assert routes[0][0] == f"git/blobs/{oid}"
    with pytest.raises(BootstrapError, match="digest"):
        blobs.read(oid, "5" * 64)


@pytest.mark.parametrize(
    "coordinates",
    [
        ["--event", "pull_request"],
        ["--event", "pull_request", "--pull-number", "24"],
        ["--event", "push", "--pull-number", "24"],
    ],
)
def test_invocation_refuses_partial_or_cross_event_identity(tmp_path, coordinates):
    output = tmp_path / "output"
    with pytest.raises(SystemExit) as error:
        main(
            [
                "tested",
                "--repository",
                str(tmp_path),
                "--output",
                str(output),
                "--tested",
                TESTED,
                "--runner",
                "linux",
                "--image",
                "ubuntu:fixture",
                "--runtime",
                "3.13.9",
                *coordinates,
            ]
        )
    assert error.value.code == 2
    assert not output.exists()
