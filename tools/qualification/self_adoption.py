"""Run with Python 3.13 from a clean checkout. No live launcher writes."""

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PACKAGES = ("core", "github", "usage", "agent-cost", "tia", "viewer")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(wheels, expected, site, python, probe):
    actual = {p.name: digest(p) for p in wheels.glob("*.whl")}
    if not expected or actual != expected:
        raise ValueError("wheel inventory mismatch")
    if probe["python"] != python or probe["provider"] != "0.2.0":
        raise ValueError("incompatible interpreter or provider")
    if not probe["modules"] or any(
        not Path(p).resolve().is_relative_to(site.resolve())
        for p in probe["modules"].values()
    ):
        raise ValueError("non-installed import")


def rehearsal(root, old, new):
    launcher = root / "aitm"
    launcher.symlink_to(old)

    def switch(target):
        with tempfile.TemporaryDirectory(dir=root) as folder:
            stage = Path(folder) / "next"
            stage.symlink_to(target)
            stage.replace(launcher)
        if not launcher.samefile(target):
            raise ValueError("switch failed")

    switch(new)
    try:
        raise InterruptedError("simulated interrupted cutover")
    except InterruptedError:
        switch(old)


def compare_reads(expected, read):
    """Require two complete, fresh reads against a separately retained baseline."""
    if (
        not expected["choices"]
        or not expected["observations"]
        or any(
            cell["complete"] is not True or not cell["version"]
            for cell in expected["observations"].values()
        )
    ):
        raise ValueError("incomplete baseline")
    pin = json.dumps(expected, sort_keys=True, allow_nan=False)
    for _ in range(2):
        observed = read()
        if json.dumps(observed, sort_keys=True, allow_nan=False) != pin:
            raise ValueError("board observation changed or incomplete")
    return observed


def project_owner(repo, project, pinned):
    if repo != "kburson/aitm" or project != pinned:
        raise ValueError("foreign project")
    return repo.split("/")[0]


def project24_reads(get, scope, actor, item, issue, expected):
    """Read-only installed witness. Cannot establish a native completion."""
    from dataclasses import asdict
    from aitm_core.providers.housekeeping import Target
    from aitm_github.live_housekeeping import Live, list_project_fields
    from aitm_github.project24 import (
        CHOICES,
        FIELDS,
        PROJECT,
        ProjectBindings,
        disposition,
    )

    owner = project_owner(scope.repo, scope.project, PROJECT)
    if set(expected) != set(FIELDS):
        raise ValueError("wrong qualification scope")

    def read():
        rows = tuple(list_project_fields(get, owner, 24))
        choices = disposition(rows)
        binding = ProjectBindings(scope.repo, ((scope.story, scope.item),), rows)
        live = Live(get, scope, actor, owner, 24, item, issue, binding)
        observations = {
            field: asdict(live.observe(scope, Target(scope.repo, scope.story, field)))
            for field in FIELDS
        }
        return dict(choices=choices, observations=observations)

    confirmed = compare_reads(dict(choices=dict(CHOICES), observations=expected), read)
    return dict(
        story=scope.story,
        project=scope.project,
        item=scope.item,
        issue=issue,
        **confirmed,
    )


def verify_profiles(ids, user, default):
    if (
        len(set(ids)) != 14
        or len(ids) != 14
        or user["path"] != "aitm.user.toml"
        or default["path"] != "aitm.default.toml"
        or user["digest"] == default["digest"]
        or user["workflow"] != default["workflow"]
        or user["guards"] != ids
        or default["guards"] != ids
    ):
        raise ValueError("unqualified policy pair")


def profiles(ids):
    import tomllib
    from types import SimpleNamespace as NS
    from aitm_core.config import _committed_file, require_config
    from aitm_core.ext.registry import load_extensions
    from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
    from aitm_core.machine.profile import load_profile
    from aitm_core.machine.slots import WORKFLOW_BUILTINS
    from aitm_core.models.config import CommittedConfig
    from aitm_core.store.objects import Repository

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = Path(__file__).resolve().parents[2]
        run("git", "clone", "-q", "--no-local", src, root)
        repo = Repository(root, "refs/heads/planning")

        def check():
            rev = run("git", "rev-parse", "HEAD", cwd=root)
            tree = run("git", "rev-parse", rev + "^{tree}", cwd=root)
            selected = require_config(repo, tree)
            config = CommittedConfig.model_validate(
                tomllib.loads(selected.content.decode())
            )
            policy = NS(
                config=config,
                revision=rev,
                tree=tree,
                source=selected,
                workflow=_committed_file(repo, tree, config.workflow.file),
            )
            profile = load_profile(policy)
            registry = load_extensions(policy, builtins=WORKFLOW_BUILTINS)
            calls = list(profile.states[-1].on_enter)
            if (
                config.enforcement.mode != "enforce"
                or not validate_profile(profile, registry, HOSTED_DELIVERY).available
                or registry.extension_status("github").registration is None
                or calls[:1] != [HOSTED_DELIVERY.terminal_guard]
            ):
                raise ValueError("unavailable hosted profile")
            return dict(
                path=selected.path,
                revision=rev,
                tree=tree,
                digest=selected.digest,
                workflow=policy.workflow.digest,
                guards=calls[1:],
            )

        user = check()
        run("git", "rm", "aitm.user.toml", cwd=root)
        run(
            "git",
            "-c",
            "user.name=Qualification",
            "-c",
            "user.email=qualification@example.invalid",
            "commit",
            "-qm",
            "Exercise fallback",
            cwd=root,
        )
        default = check()
        verify_profiles(ids, user, default)
        return [user, default]


def inspect_install():
    import importlib
    import sysconfig
    from types import SimpleNamespace as NS

    import tomllib
    from aitm_core.ext.registry import load_extensions
    from aitm_core.machine.housekeeping import HOUSEKEEPING
    from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
    from aitm_core.machine.profile import WorkflowProfile
    from aitm_core.machine.slots import WORKFLOW_BUILTINS
    from aitm_core.setup.defaults import WORKFLOW
    from aitm_github import extension

    raw = tomllib.loads(WORKFLOW)
    raw["source"] = dict(
        path="workflow.toml",
        revision="a" * 40,
        tree="b" * 40,
        digest=hashlib.sha256(WORKFLOW.encode()).hexdigest(),
    )
    policy = NS(config=NS(extensions=NS(enabled=()), guards=NS(mode="enforce")))
    registry = load_extensions(policy, builtins=WORKFLOW_BUILTINS)
    ids = [h.id for h in HOUSEKEEPING]
    slots = [
        s.id
        for s in WORKFLOW_BUILTINS
        if s.id in ids and s.version == 1 and set(s.placements) == {"onEnter", "onExit"}
    ]
    if (
        len(set(ids)) != 14
        or sorted(slots) != sorted(ids)
        or raw["states"][-1]["onEnter"] != [HOSTED_DELIVERY.terminal_guard, *ids]
    ):
        raise ValueError("wrong housekeeping capabilities")
    if not validate_profile(
        WorkflowProfile.model_validate(raw), registry, HOSTED_DELIVERY
    ).available:
        raise ValueError("invalid shipped workflow")
    names = ["aitm_" + n.replace("-", "_") for n in PACKAGES]
    return dict(
        python=platform.python_version(),
        provider=extension().version,
        guards=ids,
        profiles=profiles(ids),
        registered_placements=["onEnter", "onExit"],
        configured="done.onEnter",
        site=sysconfig.get_path("purelib"),
        modules={n: importlib.import_module(n).__file__ for n in names},
    )


def run(*args, cwd=None, env=None):
    return subprocess.check_output(args, cwd=cwd, env=env, text=True).strip()


def usage_snapshot(home):
    roots = sorted((home / "Library/Application Support").glob("aitm-usage*"))
    result = {}
    for root in roots:
        if root.is_symlink() or not root.is_dir():
            raise ValueError("unsupported Usage root")
        signature = hashlib.sha256()
        for path in sorted(root.rglob("*")):
            value = (
                str(path.readlink())
                if path.is_symlink()
                else digest(path)
                if path.is_file()
                else None
            )
            signature.update(json.dumps([str(path.relative_to(root)), value]).encode())
        result[str(root)] = signature.hexdigest()
    return result


def build():
    usage = usage_snapshot(Path.home())
    if sys.version_info[:2] != (3, 13) or run("git", "status", "--porcelain"):
        raise ValueError("need Python 3.13 and clean tree")
    rev = run("git", "rev-parse", "HEAD")
    home = Path.home()
    base = home / ".local/share/aitm/project-builds" / rev
    base.mkdir(parents=True, mode=0o700, exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=base))
    wheels = dest / "wheels"
    wheels.mkdir()
    launchers = {
        k: str((home / ".local/bin" / k).resolve())
        for k in ("aitm", "aitm-tia", "aitm-usage", "aitm-effort")
    }

    (dest / "previous.json").write_text(
        json.dumps(dict(launchers=launchers, usage=usage))
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        run("git", "clone", "--quiet", "--no-local", "--no-checkout", ".", root / "src")
        src = root / "src"
        run("git", "checkout", "--quiet", "--detach", rev, cwd=src)
        for name in PACKAGES:
            run(
                "uv",
                "build",
                "--wheel",
                "--no-sources",
                "--out-dir",
                wheels,
                cwd=src / "packages" / ("aitm-" + name),
            )
        hashes = {p.name: digest(p) for p in wheels.glob("*.whl")}
        if len(hashes) != len(PACKAGES):
            raise ValueError("incomplete build")
        lock = dest / "requirements.txt"
        deps = run(
            "uv",
            "export",
            "--frozen",
            "--no-dev",
            "--no-emit-workspace",
            "--no-header",
            cwd=src,
        )
        lock.write_text(
            deps
            + "\n"
            + "".join(
                f"{(wheels / k).as_uri()} --hash=sha256:{v}\n"
                for k, v in hashes.items()
            )
        )
        venv = dest / "venv"
        python = venv / "bin/python"
        run("uv", "venv", "--python", sys.executable, venv, cwd=root)
        run(
            "uv",
            "pip",
            "install",
            "--python",
            python,
            "--require-hashes",
            "--only-binary",
            ":all:",
            "-r",
            lock,
            cwd=root,
        )
        run("uv", "pip", "check", "--python", python, cwd=root)
        env = {"HOME": tmp, "PATH": os.defpath, "PYTHONNOUSERSITE": "1"}
        probe = json.loads(
            run(
                python,
                "-I",
                src / "tools/qualification/self_adoption.py",
                "--probe",
                cwd=root,
                env=env,
            )
        )
        if probe["profiles"][0]["revision"] != rev or probe["profiles"][0][
            "tree"
        ] != run("git", "rev-parse", rev + "^{tree}"):
            raise ValueError("policy probe did not inspect the build revision")
        site = Path(probe["site"]).resolve()
        if not site.is_relative_to(venv):
            raise ValueError("foreign environment")
        verify(wheels, hashes, site, platform.python_version(), probe)
        cli = venv / "bin/aitm"
        run(python, "-I", cli, "--help", cwd=root, env=env)
        old = root / "previous-aitm"
        shutil.copyfile(launchers["aitm"], old)
        rehearsal(root, old, cli)
        if digest(root / "aitm") != digest(Path(launchers["aitm"])):
            raise ValueError("restore mismatch")
        manifest = dict(
            revision=rev,
            tree=run("git", "rev-parse", rev + "^{tree}"),
            wheels=hashes,
            requirements=digest(lock),
            dependencies=run(
                "uv", "pip", "freeze", "--python", python, cwd=root
            ).splitlines(),
            launchers=launchers,
            usage=usage,
            executable=str(python),
            **probe,
        )
        if usage_snapshot(home) != usage or any(
            str((home / ".local/bin" / k).resolve()) != v for k, v in launchers.items()
        ):
            raise ValueError("Usage or launcher changed during qualification")
        (dest / "manifest.json").write_text(json.dumps(manifest, indent=2))
        print(dest)


if __name__ == "__main__":
    if sys.argv[1:] == ["--probe"]:
        print(json.dumps(inspect_install()))
    else:
        build()
