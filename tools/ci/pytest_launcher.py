"""Invoke the selected Python's pytest and xdist without interpreting CI receipts."""

import os
import subprocess
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO


@dataclass(frozen=True, slots=True)
class PytestOptions:
    workers: int = 0
    coverage: bool = False
    fixtures: Path | None = None
    junit: Path | None = None
    junit_prefix: str | None = None
    durations: int | None = None
    selection_file: Path | None = None
    expression: str | None = None
    verbose: bool = False
    traceback: str | None = None
    stdout: int | IO[bytes] | IO[str] | None = None
    stderr: int | IO[bytes] | IO[str] | None = None
    text: bool = False
    check: bool = True
    timeout: float | None = None


@dataclass(frozen=True, slots=True)
class PytestRuntime:
    root: Path
    observer: str = "tools.ci.pytest_evidence"
    config: Path | str | None = None
    cwd: Path | None = None
    clear_addopts: bool = False
    executable: Path | str = field(default_factory=lambda: sys.executable)

    def __post_init__(self) -> None:
        if not Path(self.executable).is_absolute():
            raise ValueError("Pytest requires an absolute Python executable")

    def collect(
        self,
        targets: Iterable[Path | str],
        receipt: Path,
        *,
        options: PytestOptions = PytestOptions(),
        environment: Mapping[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str | bytes]:
        return self._launch(targets, receipt, options, environment, collect=True)

    def run(
        self,
        targets: Iterable[Path | str],
        receipt: Path,
        *,
        options: PytestOptions = PytestOptions(),
        environment: Mapping[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str | bytes]:
        return self._launch(targets, receipt, options, environment, collect=False)

    def run_snapshot(
        self,
        targets: Iterable[Path | str],
        receipt: Path,
        *,
        fixtures: Path,
        environment: Mapping[str, str],
        collect: bool,
    ) -> subprocess.CompletedProcess[bytes]:
        """Run TIA pytest against only the selected frozen source and observer."""
        if self.config is None:
            raise ValueError("Snapshot pytest requires an explicit configuration")
        env = {**environment, "AITM_CI_PYTEST_EVIDENCE": str(receipt)}
        argv = [
            str(self.executable),
            "-P",
            "-m",
            "pytest",
            "-q",
            "-p",
            self.observer,
            "-p",
            "no:cacheprovider",
            "-c",
            str(self.config),
            "-o",
            "addopts=",
            "--rootdir",
            str(self.root),
            "--confcutdir",
            str(self.root),
            "--basetemp",
            str(fixtures),
        ]
        if collect:
            argv.append("--collect-only")
        argv.extend(("--", *map(str, targets)))
        return self._run_command(
            argv,
            env,
            PytestOptions(stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False),
        )

    def _launch(
        self,
        targets: Iterable[Path | str],
        receipt: Path,
        options: PytestOptions,
        environment: Mapping[str, str] | None,
        *,
        collect: bool,
    ) -> subprocess.CompletedProcess[str | bytes]:
        env = dict(os.environ if environment is None else environment)
        env["AITM_CI_PYTEST_EVIDENCE"] = str(receipt)
        if self.clear_addopts:
            env.pop("PYTEST_ADDOPTS", None)
        argv = [str(self.executable)]
        if options.coverage:
            argv.extend(("-m", "coverage", "run"))
        argv.extend(
            (
                "-m",
                "pytest",
                "-p",
                self.observer,
                "-p",
                "no:cacheprovider",
                "--rootdir",
                str(self.root),
            )
        )
        if self.config is not None:
            argv.extend(("-c", str(self.config)))
        argv.append("-v" if options.verbose else "-q")
        if options.traceback is not None:
            argv.append(f"--tb={options.traceback}")
        if collect:
            argv.append("--collect-only")
        if options.workers:
            if env.get("PYTEST_DISABLE_PLUGIN_AUTOLOAD"):
                argv.extend(("-p", "xdist.plugin"))
            argv.extend(("-n", str(options.workers), "--dist", "worksteal"))
        if options.fixtures is not None:
            argv.extend(("--basetemp", str(options.fixtures)))
        if options.junit is not None:
            argv.append(f"--junitxml={options.junit}")
        if options.junit_prefix is not None:
            argv.append(f"--junit-prefix={options.junit_prefix}")
        if options.durations is not None:
            argv.append(f"--durations={options.durations}")
        if options.expression is not None:
            argv.extend(("-k", options.expression))
        if options.selection_file is not None:
            argv.append(f"@{options.selection_file}")
        argv.extend(map(str, targets))
        return self._run_command(argv, env, options)

    def _run_command(
        self,
        argv: list[str],
        env: Mapping[str, str],
        options: PytestOptions,
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            argv,
            cwd=self.cwd,
            env=env,
            stdout=options.stdout,
            stderr=options.stderr,
            text=options.text,
            check=options.check,
            timeout=options.timeout,
        )
