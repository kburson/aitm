"""Prepare exact CI inputs from trusted Git objects and pinned historical blobs."""

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

# Direct use requires Python's isolated mode and an independently checked-out pin.
if __name__ == "__main__":
    if not sys.flags.isolated:
        raise SystemExit("run this trusted entry point with Python -I")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.ci.github_transport import GhTransport
from tools.ci.path_map import MAP_PATH, SELECTOR_PATH, TrustedGit

OBSERVER = "tools/ci/pytest_evidence.py"
POLICY = "tools/ci/policy.json"
LOCK = "packages/aitm-usage/uv.lock"
CONFIGURATION = "packages/aitm-usage/pyproject.toml"
PRODUCT = "packages/aitm-usage/src/aitm_usage/"
BOOTSTRAP_BASE = "f80f22645e2008c4cac9dc6e4003640bba976b5f"
BOOTSTRAP_OBSERVER = (
    "839b73cdcc1e44f45af78bcebdbf53e9adfeee67",
    "dd08c448cafe1ef0e6f5b8eba660d8485bfe76657c109c5249e86efd735025d1",
)
BOOTSTRAP_POLICY = (
    "b93942fb31a999702ed1c2ad14035b1a5a1d22a4",
    "dae97b53685c6c5f079de479ef49a0dfb5c522f4c2aae9a8bfdc5618286c71a2",
)


class BootstrapError(ValueError):
    """Exact CI input is unavailable or disagrees with the event or pin."""


def _oid(value):
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{40}", value) is None:
        raise BootstrapError("expected an exact Git object ID")
    return value


class HistoricalBlobs:
    def __init__(self, transport: GhTransport):
        self.transport = transport

    def read(self, oid, digest):
        oid = _oid(oid)
        payload = json.loads(self.transport.rest(f"git/blobs/{oid}", max_body=1 << 20))
        if (
            not isinstance(payload, dict)
            or payload.get("sha") != oid
            or payload.get("encoding") != "base64"
            or not isinstance(payload.get("content"), str)
        ):
            raise BootstrapError("unexpected historical Git blob response")
        try:
            data = base64.b64decode(
                "".join(payload["content"].splitlines()), validate=True
            )
        except (ValueError, binascii.Error):
            raise BootstrapError("invalid historical Git blob bytes") from None
        object_id = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if object_id != oid or hashlib.sha256(data).hexdigest() != digest:
            raise BootstrapError("historical Git blob digest disagreement")
        return data


@dataclass(frozen=True)
class ExactInputs:
    git: TrustedGit
    base: str | None
    tested: str
    head: str | None

    def __post_init__(self):
        if self.git.head() != _oid(self.tested):
            raise BootstrapError("checkout disagrees with the tested commit")
        if (self.base is None) != (self.head is None):
            raise BootstrapError("pull request inputs are incomplete")
        if self.base is not None and self.git.parents(self.tested) != (
            _oid(self.base),
            _oid(self.head),
        ):
            raise BootstrapError("tested merge parents disagree with the event")

    def base_files(self, *paths):
        if self.base is None:
            raise BootstrapError("trusted base is required")
        entries = self.git.entries(self.base, *paths)
        bound = {}
        for entry in entries:
            name = entry.path.decode("utf-8")
            if (
                name not in paths
                or name in bound
                or entry.kind != "blob"
                or entry.mode not in ("100644", "100755")
            ):
                raise BootstrapError(f"expected one regular base blob for {name}")
            bound[name] = self.git.blob(entry.object_id)
        return bound


def _full(source):
    return {
        "schema": "aitm.path-selection/v1",
        "mode": "full",
        "tests": [],
        "key": "full",
        "source": source,
    }


def _entries(inputs, revision):
    return {
        entry.path.decode("utf-8"): {
            "mode": entry.mode,
            "type": entry.kind,
            "sha": entry.object_id,
        }
        for entry in inputs.git.entries(revision)
    }


def selection(inputs, pull_number):
    if inputs.base is None:
        return _full("push")
    bundle = inputs.base_files(MAP_PATH, SELECTOR_PATH)
    if not bundle:
        return _full("absent")
    if len(bundle) != 2:
        raise BootstrapError("trusted selector inputs are incomplete")
    document = json.loads(bundle[MAP_PATH])
    name = "_aitm_exact_base_selector"
    module = ModuleType(name)
    sys.modules[name] = module
    try:
        exec(compile(bundle[SELECTOR_PATH], SELECTOR_PATH, "exec"), module.__dict__)
        if document.get("schema") == "aitm.path-map/v2":
            before, after = (
                _entries(inputs, rev) for rev in (inputs.base, inputs.tested)
            )
            return module.select_candidate(
                inputs.base, pull_number, before, after, document
            )
        before, after = (
            {entry.path: entry for entry in inputs.git.entries(rev)}
            for rev in (inputs.base, inputs.tested)
        )
        changes = sorted(
            path
            for path in before.keys() | after.keys()
            if before.get(path) != after.get(path)
        )
        if any(
            not path.isascii() or any(ch in path for ch in b'\r\n\t"\\')
            for path in changes
        ):
            return module.select([], document)
        return module.select([path.decode("ascii") for path in changes], document)
    finally:
        del sys.modules[name]


def product_inventory(inputs):
    return [
        entry.path.decode("utf-8").removeprefix("packages/aitm-usage/")
        for entry in inputs.git.entries(inputs.tested, PRODUCT.rstrip("/"))
        if entry.path.startswith(PRODUCT.encode()) and entry.path.endswith(b".py")
    ]


def base_inputs(inputs):
    bundle = inputs.base_files(OBSERVER, POLICY, LOCK, CONFIGURATION)
    if not all(path in bundle for path in (LOCK, CONFIGURATION)):
        raise BootstrapError("trusted base package inputs are incomplete")
    observer, policy = bundle.get(OBSERVER), bundle.get(POLICY)
    if observer is None or policy is None:
        if observer is not None or policy is not None or inputs.base != BOOTSTRAP_BASE:
            raise BootstrapError("trusted base observer inputs are incomplete")
        observer = policy = None
    return bundle, observer, policy


class BootstrapArtifacts:
    def __init__(self, root: Path):
        self.root = root
        self.evidence = root / "evidence"
        self.evidence.mkdir(parents=True, exist_ok=True)

    def receipt(self, name, document):
        (self.evidence / name).write_text(
            json.dumps(document, sort_keys=True) + "\n", encoding="utf-8"
        )

    def observer(self, observer, policy):
        directory = self.root / "observer"
        directory.mkdir()
        (directory / "pytest_evidence.py").write_bytes(observer)
        (directory / "policy.json").write_bytes(policy)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", choices=("base", "tested"))
    parser.add_argument("--event", required=True, choices=("pull_request", "push"))
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--tested", required=True)
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--pull-number", type=int)
    parser.add_argument("--runner", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--runtime", required=True)
    args = parser.parse_args(argv)
    if args.event == "pull_request":
        if args.base is None or args.head is None or not (args.pull_number or 0) > 0:
            parser.error("pull request event requires base, head and pull number")
    elif args.lane == "base" or any(
        value is not None for value in (args.base, args.head, args.pull_number)
    ):
        parser.error("push event cannot use pull request coordinates or the base lane")
    inputs = ExactInputs(
        TrustedGit(args.repository.resolve()), args.base, args.tested, args.head
    )
    decision = selection(inputs, args.pull_number)
    artifacts = BootstrapArtifacts(args.output)
    artifacts.receipt("selection.json", decision)
    if args.lane == "tested":
        artifacts.receipt("product-inventory.json", product_inventory(inputs))
    if inputs.base is None or (args.lane == "base" and decision["mode"] != "full"):
        return 0
    bundle, observer, policy = base_inputs(inputs)
    historical = observer is None
    if historical and args.lane == "base":
        client = GhTransport(
            "/usr/bin/gh",
            os.environ["GITHUB_REPOSITORY"],
            os.environ["GH_TOKEN"],
            max_bytes=1 << 20,
        )
        blobs = HistoricalBlobs(client)
        observer = blobs.read(*BOOTSTRAP_OBSERVER)
        policy = blobs.read(*BOOTSTRAP_POLICY)
    if args.lane == "base":
        artifacts.observer(observer, policy)
    identity = {
        "base": inputs.base,
        "tree": inputs.git.tree(inputs.base),
        "observer": BOOTSTRAP_OBSERVER[1]
        if historical
        else hashlib.sha256(observer).hexdigest(),
        "policy": BOOTSTRAP_POLICY[1]
        if historical
        else hashlib.sha256(policy).hexdigest(),
        "lock": hashlib.sha256(bundle[LOCK]).hexdigest(),
        "configuration": hashlib.sha256(bundle[CONFIGURATION]).hexdigest(),
        "runtime": args.runtime,
        "runner": args.runner,
        "image": args.image,
    }
    artifacts.receipt("expected-base.json", identity)
    if args.lane == "base":
        print(0 if historical else 3)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
