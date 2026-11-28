"""Qualify and run Linux contained verification with Bubblewrap."""

import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from aitm_core.verification.lanes import (
    CapturedExport,
    ContainmentCapability,
    LaunchResources,
    ProcessLaunch,
)

BUBBLEWRAP = Path("/usr/bin/bwrap")
SYSTEM_ROOTS = tuple(Path(path) for path in ("/usr", "/bin", "/sbin", "/lib", "/lib64"))
NAMESPACES = ("user", "mnt", "net", "pid")
PROBE = """\
import os
import sys
from pathlib import Path

proof, external, *outer = sys.argv[1:]
inside = [os.readlink("/proc/self/ns/" + name) for name in ("user", "mnt", "net", "pid")]
if any(first == second for first, second in zip(inside, outer)):
    raise SystemExit(10)
if Path(external).exists():
    raise SystemExit(11)
Path(proof).write_text("sandbox-active")
"""


def linux_profile(
    read_roots: tuple[Path, ...], scratch: Path, tool_paths: tuple[Path, ...]
) -> tuple[str, ...]:
    """Use read-only mounts for inputs and one writable output bind."""
    private = (*read_roots, *tool_paths)
    if any(
        not path.is_absolute() or path == Path("/") or ".." in path.parts
        for path in (*private, scratch)
    ):
        raise ValueError("Linux containment needs absolute, bounded paths.")
    if any(
        scratch.is_relative_to(path) or path.is_relative_to(scratch)
        for path in (
            *private,
            *SYSTEM_ROOTS,
            Path("/proc"),
            Path("/dev"),
            Path("/etc/ld.so.cache"),
        )
    ):
        raise ValueError("Linux containment needs disjoint input and output paths.")

    argv = [
        "--unshare-user",
        "--unshare-net",
        "--unshare-ipc",
        "--unshare-pid",
        "--unshare-uts",
        "--disable-userns",
        "--cap-drop",
        "ALL",
        "--die-with-parent",
        "--new-session",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--ro-bind-try",
        "/etc/ld.so.cache",
        "/etc/ld.so.cache",
    ]
    for root in SYSTEM_ROOTS:
        argv.extend(("--ro-bind-try", str(root), str(root)))
    for path in dict.fromkeys(private):
        if not any(path.is_relative_to(root) for root in SYSTEM_ROOTS):
            argv.extend(("--ro-bind", str(path), str(path)))
    argv.extend(("--bind", str(scratch), str(scratch), "--remount-ro", "/"))
    return tuple(argv)


def probe_linux(helper: Path = BUBBLEWRAP) -> ContainmentCapability:
    label = "Linux Bubblewrap"
    if sys.platform != "linux":
        return ContainmentCapability(None, f"{label} requires an actual Linux host.")
    if not os.access(helper, os.X_OK):
        return ContainmentCapability(None, f"{label} is missing or not executable.")
    try:
        namespaces = tuple(os.readlink(f"/proc/self/ns/{name}") for name in NAMESPACES)
        with TemporaryDirectory(prefix="aitm-linux-probe-") as temporary:
            directory = Path(temporary).resolve()
            scratch = directory / "output"
            scratch.mkdir()
            external = directory / "private.txt"
            external.write_text("outside the sandbox")
            python = Path(sys.executable).resolve(strict=True)
            library = Path(sys.base_prefix).resolve(strict=True)
            proof = scratch / "proof"
            profile = linux_profile((library,), scratch, (python,))
            result = subprocess.run(
                (
                    helper,
                    *profile,
                    "--chdir",
                    scratch,
                    "--",
                    python,
                    "-B",
                    "-c",
                    PROBE,
                    proof,
                    external,
                    *namespaces,
                ),
                cwd=scratch,
                env={"PATH": os.defpath, "HOME": str(scratch), "TMPDIR": str(scratch)},
                capture_output=True,
                timeout=10,
                check=False,
            )
            if result.returncode == 0 and proof.read_text() == "sandbox-active":
                return ContainmentCapability("contained", f"{label} qualified.")
            return ContainmentCapability(
                None,
                f"{label} could not enforce the required namespaces and mounts "
                f"(exit {result.returncode}).",
            )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return ContainmentCapability(
            None, f"{label} probe unavailable: {type(error).__name__}."
        )


class LinuxLane:
    def probe(self) -> ContainmentCapability:
        return probe_linux()

    def command(self, resources: LaunchResources) -> ProcessLaunch:
        scratch = resources.scratch.resolve(strict=True)
        launch = CapturedExport().command(replace(resources, scratch=scratch))
        runtime = resources.environment
        tools = runtime.receipt.identity.tools
        python = Path(tools.python).resolve(strict=True)
        installer = Path(tools.installer).resolve(strict=True)
        cwd = launch.cwd.resolve(strict=True)
        profile = linux_profile(
            (cwd, runtime.directory.resolve(strict=True), python.parent.parent),
            scratch,
            (python, installer),
        )
        return replace(
            launch,
            argv=(str(BUBBLEWRAP), *profile, "--chdir", str(cwd), "--", *launch.argv),
        )


def adapter() -> LinuxLane:
    return LinuxLane()
