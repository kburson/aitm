"""Run Coverage.py with the selected Python for one product shard."""

import os
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CoverageRuntime:
    executable: Path | str = field(default_factory=lambda: sys.executable)

    def write_report(
        self, raw_files: Iterable[Path | str], data_file: Path, report: Path
    ) -> None:
        """Combine the selected raw data without consuming it and emit JSON."""
        env = dict(os.environ, COVERAGE_FILE=str(data_file))
        coverage = [str(self.executable), "-m", "coverage"]
        subprocess.run(
            [*coverage, "combine", "--quiet", "--keep", *map(str, raw_files)],
            env=env,
            check=True,
        )
        subprocess.run(
            [*coverage, "json", "--quiet", "-o", str(report)], env=env, check=True
        )
