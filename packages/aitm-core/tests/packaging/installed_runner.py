"""Qualify one supplied Core wheel in the common copied C5 harness."""

import argparse
import configparser
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath
from platform import machine, platform, python_version
from tempfile import TemporaryDirectory

PACKAGE = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name("suite_manifest.json")
GROUPS = (
    "transition",
    "guarded_contracts",
    "reference_legacy",
    "performance",
    "native",
    "installed_cli",
    "darwin",
    "linux",
    "smoke",
)
ROOT_CONFIG = "tests/packaging/harness-pytest.ini"
# The wheel job proves the built CLI installs and every command is reachable.
# Full qualification also retains the installed native integration group.
# "pr" fits the 10-minute CI budget; "full" adds the installed performance
# budgets and runs nightly and on demand.
PROFILES = {"pr", "full"}
IDENTITY_PROBE = """
from hashlib import sha256
from importlib.metadata import distribution
from json import dumps, loads
from pathlib import Path
from sys import argv, executable, prefix
from zipfile import ZipFile

import aitm_core

dist = distribution("aitm-core")
root = Path(prefix).resolve()
module = Path(aitm_core.__file__).resolve()
launcher = Path(executable).with_name("aitm").resolve(strict=True)
record = dist.read_text("RECORD")
direct = loads(dist.read_text("direct_url.json") or "{}")
assert not direct.get("dir_info", {}).get("editable"), "editable Core install"
assert module == dist.locate_file("aitm_core/__init__.py").resolve()
assert module.is_relative_to(root) and launcher.is_relative_to(root)
assert {module, launcher} <= {dist.locate_file(p).resolve() for p in dist.files}
assert record, "missing installed RECORD"
with ZipFile(argv[1]) as archive:
    files = [
        name for name in archive.namelist()
        if name.startswith("aitm_core/") and not name.endswith("/")
    ]
    assert files and all(
        dist.locate_file(name).resolve().is_relative_to(root)
        and dist.locate_file(name).read_bytes() == archive.read(name)
        for name in files
    ), "installed Core payload differs from the supplied wheel"
print(dumps({"version": dist.version, "record_sha256": sha256(record.encode()).hexdigest(),
             "launcher_sha256": sha256(launcher.read_bytes()).hexdigest(),
             "matched_product_files": len(files)}))
"""


class QualificationError(ValueError):
    """The supplied artifact or its qualification evidence is incomplete."""


@dataclass(frozen=True)
class WheelArtifact:
    path: Path
    sha256: str
    source: str
    requirements: Path


@dataclass(frozen=True)
class PackageReport:
    source: str
    wheel_sha256: str
    requirements_sha256: str
    suite_manifest_sha256: str
    harness_sha256: str
    platform: str
    machine: str
    python: str
    reference_laptop: bool
    profile: str
    installed: dict
    suites: dict

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)


def _digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def read_artifact(
    manifest: Path, expected_digest: str | None = None, source: str | None = None
) -> WheelArtifact:
    manifest = manifest.resolve(strict=True)
    payload = manifest.read_bytes()
    if expected_digest is not None and sha256(payload).hexdigest() != expected_digest:
        raise QualificationError("artifact manifest SHA-256 differs")
    data = json.loads(payload)
    wheel = data["wheel"]
    if Path(wheel).name != wheel or not re.fullmatch(
        r"aitm_core-[A-Za-z0-9_.+!-]+-py3-none-any\.whl", wheel
    ):
        raise QualificationError("invalid Core wheel name")
    if source is not None and data["source"] != source:
        raise QualificationError("artifact manifest source differs")
    requirements = manifest.parent / "requirements.txt"
    if _digest(requirements) != data["requirements_sha256"]:
        raise QualificationError("qualification requirements SHA-256 differs")
    artifact = WheelArtifact(
        manifest.parent / wheel, data["sha256"], data["source"], requirements
    )
    if _digest(artifact.path) != artifact.sha256:
        raise QualificationError("wheel SHA-256 differs from the supplied identity")
    return artifact


def load_manifest(path: Path) -> dict[str, list[str]]:
    payload = json.loads(path.read_text())
    if (
        not isinstance(payload, dict)
        or payload.pop("schema", None) != ("aitm.core-installed-suites/v1")
        or set(payload) != set(GROUPS)
    ):
        raise QualificationError("required suite groups are missing or invalid")
    seen = set()
    for group, selectors in payload.items():
        if not isinstance(selectors, list) or not selectors:
            raise QualificationError(f"empty suite group: {group}")
        for selector in selectors:
            if not isinstance(selector, str):
                raise QualificationError("invalid test selector")
            file, _, node = selector.partition("::")
            parts = PurePosixPath(file).parts
            if (
                len(parts) < 3
                or parts[0] != "tests"
                or ".." in parts
                or not file.endswith(".py")
                or (selector.endswith("::") and not node)
                or selector in seen
                or not (PACKAGE / file).is_file()
            ):
                raise QualificationError(f"invalid test selector: {selector}")
            seen.add(selector)
    return payload


def stage_harness(root: Path) -> Path:
    harness = root.resolve() / "packages/aitm-core"
    shutil.copytree(
        PACKAGE / "tests",
        harness / "tests",
        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
    )
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(harness / ROOT_CONFIG)
    settings = {
        "addopts": ini["pytest"]["addopts"],
        "testpaths": ini["pytest"]["testpaths"].split(),
        "markers": ini["pytest"]["markers"].strip().splitlines(),
    }
    config = harness / "pyproject.toml"
    config.write_text(
        "[tool.pytest.ini_options]\n"
        + "".join(f"{key} = {json.dumps(value)}\n" for key, value in settings.items())
    )
    assert (
        tomllib.loads(config.read_text())["tool"]["pytest"]["ini_options"] == settings
    )
    return harness


def _environment(interpreter: Path, reference_laptop: bool) -> dict[str, str]:
    cleared = {
        "AITM_C59_PREINSTALLED",
        "AITM_C52_REFERENCE_LAPTOP",
        "PYTHONPATH",
        "PYTHONHOME",
        "PYTEST_ADDOPTS",
        "PYTEST_PLUGINS",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
        "UV_PROJECT_ENVIRONMENT",
        "VIRTUAL_ENV",
    }
    env = {key: value for key, value in os.environ.items() if key not in cleared}
    env["PYTHONNOUSERSITE"] = "1"
    env["PATH"] = f"{interpreter.parent}{os.pathsep}{env.get('PATH', os.defpath)}"
    if reference_laptop:
        env["AITM_C52_REFERENCE_LAPTOP"] = "1"
    return env


def _run(args, *, cwd, env, expected=0) -> str:
    result = subprocess.run(
        args, cwd=cwd, env=env, check=False, capture_output=True, text=True
    )
    if result.returncode != expected:
        raise QualificationError(
            f"{args[0]} returned {result.returncode}, expected {expected}\n"
            f"{result.stdout}{result.stderr}"
        )
    return result.stdout


def _pytest(interpreter: Path, harness: Path, receipt: Path, options=()) -> tuple:
    return (
        interpreter,
        "-m",
        "pytest",
        "-q",
        "-s",
        "--rootdir",
        harness,
        "--confcutdir",
        harness,
        "-c",
        harness / ROOT_CONFIG,
        "--import-mode=importlib",
        "--basetemp",
        receipt.with_suffix(".tmp"),
        "-p",
        "tests.performance.unit_receipt",
        "--c52-unit-receipt",
        receipt,
        *options,
    )


def _collect_suite(interpreter, harness, env, root, group, selectors) -> list[str]:
    inventory_path = root / f"{group}-inventory.json"
    _run(
        (
            *_pytest(interpreter, harness, inventory_path, ("--collect-only",)),
            *selectors,
        ),
        cwd=harness,
        env=env,
    )
    inventory = json.loads(inventory_path.read_text())
    nodes = inventory.get("collections", {}).get("local", [])
    for selector in selectors:
        if not any(
            node == selector
            or node.startswith(selector + "::")
            or node.startswith(selector + "[")
            for node in nodes
        ):
            raise QualificationError(f"required selector did not collect: {selector}")
    if not nodes or len(nodes) != len(set(nodes)):
        raise QualificationError(f"invalid installed suite inventory: {group}")
    return nodes


def _execute_suite(
    interpreter, harness, env, root, group, selectors, *, workers=0
) -> dict:
    nodes = _collect_suite(interpreter, harness, env, root, group, selectors)
    receipt_path = root / f"{group}.json"
    options = ("-n", str(workers), "--dist=loadfile") if workers else ()
    expected_collections = (
        {f"gw{worker}": nodes for worker in range(workers)}
        if workers
        else {"local": nodes}
    )
    output = _run(
        (*_pytest(interpreter, harness, receipt_path, options), *selectors),
        cwd=harness,
        env=env,
    )
    receipt = json.loads(receipt_path.read_text())
    if (
        receipt["collections"] != expected_collections
        or receipt["exitstatus"]
        or receipt["unsuccessful"]
        or receipt["calls"] != dict.fromkeys(nodes, 1)
    ):
        raise QualificationError(f"incomplete installed suite: {group}\n{output}")
    return {"nodes": nodes, "stdout": output, "workers": workers}


def _verify_harness(interpreter, harness, env, root) -> None:
    unit = harness / "tests/unit/c59_guard_probe.py"
    integration = harness / "tests/integration/c59_origin_probe.py"
    marker = root / "unexpected-process"
    integration_source = """
from pathlib import Path

import tests.support


def test_configuration(pytestconfig):
    root = Path(__file__).resolve().parents[2]
    assert pytestconfig.rootpath == root
    assert Path(pytestconfig.getoption("confcutdir")) == root
    assert pytestconfig.inipath == root / "tests/packaging/harness-pytest.ini"
    assert pytestconfig.getoption("importmode") == "importlib"
    assert any(line.startswith("post_release:") for line in pytestconfig.getini("markers"))
    assert Path(tests.support.__file__).resolve() == root / "tests/support/__init__.py"
    loaded = {Path(plugin.__file__).resolve() for plugin in pytestconfig.pluginmanager.get_plugins()
              if hasattr(plugin, "__file__")}
    assert root / "tests/conftest.py" in loaded
"""
    process_code = f"from pathlib import Path; Path({str(marker)!r}).touch()"
    unit_source = f"""
import socket
import subprocess
import sys
from pathlib import Path


def test_network(pytestconfig):
    root = Path(__file__).resolve().parents[2]
    loaded = {{Path(plugin.__file__).resolve() for plugin in pytestconfig.pluginmanager.get_plugins()
              if hasattr(plugin, "__file__")}}
    assert root / "tests/unit/conftest.py" in loaded
    socket.socket()


def test_process():
    subprocess.run([sys.executable, "-c", {process_code!r}])
"""
    unit.write_text(unit_source)
    integration.write_text(integration_source)
    try:
        _execute_suite(
            interpreter,
            harness,
            env,
            root,
            "configuration",
            (integration.relative_to(harness).as_posix(),),
        )
        guard = root / "guard-probe.json"
        diagnostics = _run(
            (
                *_pytest(interpreter, harness, guard),
                unit.relative_to(harness).as_posix(),
            ),
            cwd=harness,
            env=env,
            expected=1,
        )
        outcomes = json.loads(guard.read_text())["unsuccessful"]
        if (
            not all(
                text in diagnostics
                for text in (
                    "network forbidden in unit tests",
                    "subprocess forbidden in unit tests",
                )
            )
            or sorted(
                (node.rsplit("::", 1)[1], phase, outcome)
                for node, phase, outcome in outcomes
            )
            != [("test_network", "call", "failed"), ("test_process", "call", "failed")]
            or marker.exists()
        ):
            raise QualificationError("copied harness did not enforce the unit guards")
    finally:
        unit.unlink()
        integration.unlink()


def _harness_digest(harness: Path) -> str:
    entries = [
        (path.relative_to(harness).as_posix(), _digest(path))
        for path in sorted(harness.rglob("*"))
        if path.is_file()
    ]
    return sha256(json.dumps(entries).encode()).hexdigest()


def run_installed_suites(
    artifact: WheelArtifact,
    suite_manifest: Path,
    host: str,
    *,
    reference_laptop: bool = False,
    profile: str = "full",
) -> PackageReport:
    if profile not in PROFILES:
        raise QualificationError(f"unknown qualification profile: {profile}")
    if not re.fullmatch(r"[a-f0-9]{64}", artifact.sha256) or (
        _digest(artifact.path) != artifact.sha256
    ):
        raise QualificationError("wheel SHA-256 differs from the supplied identity")
    if host not in {"darwin", "linux"} or host != sys.platform:
        raise QualificationError(f"unsupported qualification platform: {host}")
    if not re.fullmatch(r"[a-f0-9]{40,64}", artifact.source):
        raise QualificationError("invalid artifact source commit")
    manifest = load_manifest(suite_manifest)
    manifest_sha = _digest(suite_manifest)
    with TemporaryDirectory(prefix="aitm-installed-core-") as temporary:
        root = Path(temporary).resolve()
        wheel = root / artifact.path.name
        shutil.copyfile(artifact.path, wheel)
        if _digest(wheel) != artifact.sha256:
            raise QualificationError("staged wheel SHA-256 differs")
        requirements = root / "requirements.txt"
        shutil.copyfile(artifact.requirements, requirements)
        requirements_sha = _digest(requirements)
        harness = stage_harness(root / "copied")
        harness_sha = _harness_digest(harness)
        interpreter = root / "consumer/bin/python"
        env = _environment(interpreter, reference_laptop)
        if host == "linux":
            env["AITM_REQUIRE_LINUX_CONTAINMENT"] = "1"
        _run(
            ("uv", "venv", "--python", sys.executable, interpreter.parents[1]),
            cwd=root,
            env=env,
        )
        _run(
            (
                "uv",
                "pip",
                "install",
                "--require-hashes",
                "--python",
                interpreter,
                "-r",
                requirements,
            ),
            cwd=root,
            env=env,
        )
        _run(
            ("uv", "pip", "install", "--no-deps", "--python", interpreter, wheel),
            cwd=root,
            env=env,
        )
        _run(("uv", "pip", "check", "--python", interpreter), cwd=root, env=env)
        identity = (interpreter, "-I", "-c", IDENTITY_PROBE, wheel)
        installed = json.loads(_run(identity, cwd=root, env=env))
        opt_in = {**env, "AITM_C59_PREINSTALLED": str(interpreter.parent)}
        _verify_harness(interpreter, harness, env, root)
        reports = {}
        groups = (host, "installed_cli")
        if profile == "full":
            reports["guarded_contracts"] = {
                "nodes": _collect_suite(
                    interpreter,
                    harness,
                    env,
                    root,
                    "guarded-contracts",
                    manifest["guarded_contracts"],
                ),
                "executed_in": "performance: complete guarded unit suite",
            }
            groups = ("transition", "performance", *groups, "native")
        if reference_laptop:
            groups += ("reference_legacy",)
        for group in (*groups, "smoke"):
            reports[group] = _execute_suite(
                interpreter,
                harness,
                opt_in,
                root,
                group,
                manifest[group],
                workers=2
                if host == "darwin" and group == "native" and not reference_laptop
                else 0,
            )
            print(f"Installed suite passed: {group}", flush=True)
            if group in {"transition", "performance"}:
                print(reports[group]["stdout"].rstrip(), flush=True)
        if json.loads(_run(identity, cwd=root, env=env)) != installed or (
            _digest(wheel) != artifact.sha256
        ):
            raise QualificationError(
                "Core wheel or installed RECORD changed during testing"
            )
        return PackageReport(
            artifact.source,
            artifact.sha256,
            requirements_sha,
            manifest_sha,
            harness_sha,
            platform(),
            machine(),
            python_version(),
            reference_laptop,
            profile,
            installed,
            reports,
        )


def qualify_wheel(
    artifact: WheelArtifact,
    host: str,
    *,
    reference_laptop: bool = False,
    profile: str = "full",
) -> PackageReport:
    return run_installed_suites(
        artifact, MANIFEST, host, reference_laptop=reference_laptop, profile=profile
    )


def prepare_candidate(destination: Path, source: str) -> Path:
    """Build an artifact and locked test recipe once, before qualification."""
    if not re.fullmatch(r"[a-f0-9]{40,64}", source):
        raise QualificationError("invalid artifact source commit")
    destination = destination.resolve()
    destination.mkdir(parents=True)
    requirements = destination / "requirements.txt"
    env = _environment(Path(sys.executable), False)
    _run(
        ("uv", "build", "--wheel", "--no-sources", "--out-dir", destination, PACKAGE),
        cwd=PACKAGE,
        env=env,
    )
    _run(
        (
            "uv",
            "export",
            "--locked",
            "--package",
            "aitm-core",
            "--no-emit-workspace",
            "--no-header",
            "--no-annotate",
            "-o",
            requirements,
        ),
        cwd=PACKAGE,
        env=env,
    )
    wheels = tuple(destination.glob("aitm_core-*-py3-none-any.whl"))
    if len(wheels) != 1:
        raise QualificationError("expected one universal Core wheel")
    (wheel,) = wheels
    manifest = destination / "artifact.json"
    manifest.write_text(
        json.dumps(
            {
                "wheel": wheel.name,
                "sha256": _digest(wheel),
                "source": source,
                "requirements_sha256": _digest(requirements),
            },
            sort_keys=True,
        )
        + "\n"
    )
    return manifest


def verify_matrix_reports(
    root: Path, source: str, profile: str | None = None, *, story: bool = False
) -> None:
    if story and profile != "pr":
        raise QualificationError("story qualification requires the pr profile")
    hosts = ("linux",) if story else ("linux", "darwin")
    reports = [
        json.loads((root / f"core-wheel-report-{host}" / "report.json").read_text())
        for host in hosts
    ]
    digests = (
        "wheel_sha256",
        "requirements_sha256",
        "suite_manifest_sha256",
        "harness_sha256",
    )
    for report in reports:
        for field in digests:
            value = report.get(field)
            if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
                raise QualificationError(f"invalid wheel report digest: {field}")
    fields = ("source", "profile", *digests)
    if any(
        reports[0].get(field) != report.get(field)
        for report in reports[1:]
        for field in fields
    ):
        raise QualificationError("wheel matrix reports disagree on artifact or harness")
    if profile is not None and reports[0].get("profile") != profile:
        raise QualificationError(f"wheel matrix reports are not the {profile} profile")
    for host, report in zip(hosts, reports, strict=True):
        expected = {"installed_cli", host, "smoke"}
        if report.get("profile") == "full":
            expected |= {"guarded_contracts", "transition", "performance", "native"}
        elif report.get("profile") != "pr":
            raise QualificationError(f"wheel matrix report has no profile for {host}")
        if report["source"] != source or set(report["suites"]) != expected:
            raise QualificationError(f"wheel matrix report is incomplete for {host}")
    print(
        f"Core installed wheel passed the same C5 manifest ({reports[0]['profile']}"
        f" profile) on {hosts}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    prepare = subcommands.add_parser("prepare")
    prepare.add_argument("--source", required=True)
    prepare.add_argument("--destination", type=Path, required=True)
    manifest = subcommands.add_parser("check-manifest")
    manifest.add_argument("--manifest", type=Path, required=True)
    manifest.add_argument("--expected", required=True)
    manifest.add_argument("--source", required=True)
    supplied = subcommands.add_parser("qualify")
    supplied.add_argument("--manifest", type=Path, required=True)
    supplied.add_argument("--source", required=True)
    supplied.add_argument("--report", type=Path, required=True)
    supplied.add_argument("--reference-laptop", action="store_true")
    supplied.add_argument("--profile", choices=sorted(PROFILES), default="full")
    verify = subcommands.add_parser("verify-matrix")
    verify.add_argument("--source", required=True)
    verify.add_argument("--reports", type=Path, required=True)
    verify.add_argument("--story", action="store_true")
    verify.add_argument("--profile", choices=sorted(PROFILES))
    options = parser.parse_args()
    if options.command == "prepare":
        print(_digest(prepare_candidate(options.destination, options.source)))
    elif options.command == "check-manifest":
        read_artifact(options.manifest, options.expected, options.source)
    elif options.command == "qualify":
        artifact = read_artifact(options.manifest, source=options.source)
        report = qualify_wheel(
            artifact,
            sys.platform,
            reference_laptop=options.reference_laptop,
            profile=options.profile,
        )
        options.report.write_text(report.to_json() + "\n", encoding="utf-8")
    else:
        verify_matrix_reports(
            options.reports, options.source, options.profile, story=options.story
        )


if __name__ == "__main__":
    main()
