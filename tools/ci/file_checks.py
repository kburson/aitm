"""Check maintained files in the Git index and report TypeScript applicability."""

import argparse
import codecs
import json
import os
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from aitm_usage.pricing import RateCard
from aitm_usage.qualification import decode_activation_receipt
from file_check_filesystem import FileCheckFilesystem
from path_map import TrustedGit
from python_gate import _policy_error
from verify_pr import decode_json

_FILESYSTEM = FileCheckFilesystem()

FILE_TOOLS = Path("tools/ci/file-lint")
TOOL_MANIFEST = FILE_TOOLS / "package.json"
CI_POLICY = Path("tools/ci/policy.json")
RATE_DIR = Path("packages/aitm-usage/src/aitm_usage/rates")
ACTIVATION_FIXTURE = Path("packages/aitm-usage/tests/fixtures/activation/receipt.json")
MARKDOWN_SUFFIXES = {".md", ".markdown"}
YAML_SUFFIXES = {".yml", ".yaml"}
TYPESCRIPT_SUFFIXES = {".ts", ".tsx", ".mts", ".cts"}
DEPENDENCY_FIELDS = (
    "dependencies",
    "devDependencies",
    "optionalDependencies",
    "peerDependencies",
)


class FileCheckInputs(Protocol):
    def inventory(self) -> Sequence[Path]: ...

    def require_regular(self, path: Path) -> None: ...

    def read_tracked(self, path: Path) -> bytes: ...


class TrackedCheckout:
    def __init__(self, root: Path):
        self.root = root

    def inventory(self) -> list[Path]:
        return [
            Path(os.fsdecode(name)) for name in TrustedGit(self.root).tracked_paths()
        ]

    def require_regular(self, path: Path) -> None:
        _FILESYSTEM.require_regular(self.root, path)

    def read_tracked(self, path: Path) -> bytes:
        return _FILESYSTEM.read_regular(self.root, path)


def read_json(raw: bytes, path: Path):
    # Decode explicitly so the evidence parser cannot auto-detect UTF-16 or UTF-32.
    try:
        document = decode_json(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    schema = document.get("schema") if isinstance(document, dict) else None
    if path == CI_POLICY or schema == "aitm.ci-policy/v1":
        if problem := _policy_error(document):
            raise ValueError(problem)
    if path.parent == RATE_DIR:
        try:
            rate = RateCard.from_json(raw)
        except ValueError as exc:
            raise ValueError(f"invalid rate card: {exc}") from exc
        if rate.version != path.stem:
            raise ValueError("rate card version does not match its filename")
    if path == ACTIVATION_FIXTURE or schema == "aitm-usage-activation/v1":
        try:
            decode_activation_receipt(raw)
        except ValueError as exc:
            raise ValueError(f"invalid activation receipt: {exc}") from exc
    return document


def typescript_manifest(path, document):
    if (
        path == TOOL_MANIFEST
        or path.name != "package.json"
        or not isinstance(document, dict)
    ):
        return False
    if "types" in document or "typings" in document:
        return True
    for field in ("main", "module"):
        entry = document.get(field)
        if isinstance(entry, str) and Path(entry).suffix.lower() in TYPESCRIPT_SUFFIXES:
            return True
    scripts = document.get("scripts")
    typecheck = scripts.get("typecheck") if isinstance(scripts, dict) else None
    if isinstance(typecheck, str) and typecheck.split(maxsplit=1)[:1] == ["tsc"]:
        return True
    for field in DEPENDENCY_FIELDS:
        dependencies = document.get(field)
        if isinstance(dependencies, dict) and "typescript" in dependencies:
            return True
    return False


@dataclass(frozen=True)
class LinterFailure:
    tool: str
    exit_code: int | None = None
    error: str | None = None
    during_preparation: bool = False

    def __str__(self) -> str:
        if self.exit_code is not None:
            return f"{self.tool} exited {self.exit_code}"
        if self.during_preparation:
            return f"could not prepare tracked Markdown: {self.error}"
        return f"could not run {self.tool}: {self.error}"


class FileLinters(Protocol):
    def markdown(self, files: Sequence[Path]) -> LinterFailure | None: ...

    def yaml(self, files: Sequence[Path]) -> LinterFailure | None: ...


class LinterCli:
    """Invoke the selected executables with the repository's pinned configurations."""

    def __init__(self, root: Path, markdown: Path, yaml: Path):
        self.root = root
        self.markdown_executable = markdown
        self.yaml_executable = yaml

    def _run(
        self, root: Path, tool: str, command: Sequence[str | Path]
    ) -> LinterFailure | None:
        try:
            # Stream the tool's diagnostics directly to the invoking terminal.
            result = subprocess.run(command, cwd=root, check=False)
        except OSError as exc:
            return LinterFailure(tool, error=str(exc))
        if result.returncode:
            return LinterFailure(tool, exit_code=result.returncode)
        return None

    def markdown(self, files: Sequence[Path]) -> LinterFailure | None:
        if not files:
            return None
        try:
            # The CLI discovers local and nested configs even with --config.
            with _FILESYSTEM.markdown_workspace(self.root, files) as workspace:
                return self._run(
                    workspace,
                    "markdownlint",
                    [
                        self.markdown_executable,
                        "--no-globs",
                        "--config",
                        self.root / FILE_TOOLS / ".markdownlint-cli2.yaml",
                        *(f":{path}" for path in files),
                    ],
                )
        except OSError as exc:
            return LinterFailure(
                "markdownlint", error=str(exc), during_preparation=True
            )

    def yaml(self, files: Sequence[Path]) -> LinterFailure | None:
        if not files:
            return None
        return self._run(
            self.root,
            "yamllint",
            [
                self.yaml_executable,
                "--strict",
                "--config-file",
                FILE_TOOLS / "yamllint.yaml",
                *(f"./{path}" for path in files),
            ],
        )


def yaml_lint_disabled(raw: bytes) -> bool:
    # Match yamllint's YAML encodings, including wide ASCII headers without a BOM.
    if raw.startswith((codecs.BOM_UTF32_BE, codecs.BOM_UTF32_LE)):
        encoding = "utf-32"
    elif len(raw) >= 4 and raw.startswith(b"\x00\x00\x00"):
        encoding = "utf-32-be"
    elif raw[1:4] == b"\x00\x00\x00":
        encoding = "utf-32-le"
    elif raw.startswith((codecs.BOM_UTF16_BE, codecs.BOM_UTF16_LE)):
        encoding = "utf-16"
    elif len(raw) >= 2 and raw.startswith(b"\x00"):
        encoding = "utf-16-be"
    elif raw[1:2] == b"\x00":
        encoding = "utf-16-le"
    else:
        encoding = "utf-8-sig"
    first_line = raw.decode(encoding).partition("\n")[0]
    return re.fullmatch(r"#\s*yamllint disable-file\s*", first_line) is not None


def check_files(inputs: FileCheckInputs, linters: FileLinters) -> list[str]:
    try:
        tracked = inputs.inventory()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        return [f"could not inventory tracked files: {exc}"]

    failures = []
    markdown = []
    yaml = []
    typescript = []
    for path in tracked:
        suffix = path.suffix.lower()
        if suffix in TYPESCRIPT_SUFFIXES or (
            suffix == ".json" and path.name.startswith(("tsconfig.", "tsconfig-"))
        ):
            typescript.append(path)

        if suffix not in MARKDOWN_SUFFIXES | YAML_SUFFIXES | {".json"}:
            continue
        try:
            if suffix in MARKDOWN_SUFFIXES:
                inputs.require_regular(path)
                markdown.append(path)
            elif suffix in YAML_SUFFIXES:
                if yaml_lint_disabled(inputs.read_tracked(path)):
                    raise ValueError("yamllint disable-file would skip this file")
                yaml.append(path)
            elif typescript_manifest(path, read_json(inputs.read_tracked(path), path)):
                typescript.append(path)
        except (OSError, ValueError, RecursionError) as exc:
            failures.append(f"{path}: {exc}")

    viewer = Path("packages/aitm-viewer/web")
    outside = [
        path
        for path in typescript
        if path not in (viewer / "package.json", viewer / "tsconfig.json")
        and not (path.parent == viewer / "src" and path.suffix == ".ts")
    ]
    if outside:
        candidates = ", ".join(str(path) for path in outside)
        failures.append(f"TypeScript: detected {candidates}; required lane is inactive")
    elif typescript:
        print("TypeScript: viewer checks required in file-checks")
    else:
        print("TypeScript: not applicable (no tracked product TypeScript detected)")

    for diagnostic in (linters.markdown(markdown), linters.yaml(yaml)):
        if diagnostic is not None:
            failures.append(str(diagnostic))
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--markdownlint", type=Path, required=True)
    parser.add_argument("--yamllint", type=Path, required=True)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    failures = check_files(
        TrackedCheckout(root),
        LinterCli(root, args.markdownlint.resolve(), args.yamllint.resolve()),
    )
    for failure in failures:
        print(f"File checks: {failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
