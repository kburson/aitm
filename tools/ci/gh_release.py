"""Install only the pinned GitHub CLI release into runner-owned scratch."""

import argparse
import gzip
import os
import platform
import shutil
import stat
import tarfile
import zlib
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import mkdtemp
from zipfile import BadZipFile, ZipFile

from .github_transport import GitHubTransportError, Runner, run_bounded

_VERSION = "2.97.0"
_MAX_DOWNLOAD = 64 << 20
_MAX_TAR = 128 << 20
_MAX_EXECUTABLE = 96 << 20


@dataclass(frozen=True)
class _Asset:
    name: str
    sha256: str

    @property
    def member(self) -> str:
        directory = self.name.removesuffix(".tar.gz").removesuffix(".zip")
        return f"{directory}/bin/gh"


_ASSETS = {
    ("Linux", "x86_64"): _Asset(
        f"gh_{_VERSION}_linux_amd64.tar.gz",
        "a2c9b8497e1f85b1ad0dfcb78b5a622e098801b8e461e459e88e1ee12f018112",
    ),
    ("Darwin", "arm64"): _Asset(
        f"gh_{_VERSION}_macOS_arm64.zip",
        "a58b8fd77b417a38f47a0b54d1370c59b0fcdb324ccc9ca002b0998f7c4c999e",
    ),
}


class ReleaseError(ValueError):
    """The pinned release could not be installed or verified."""


def _only_executable(members):
    if len(members) != 1:
        raise ReleaseError("GitHub CLI archive must contain one executable entry")
    return members[0]


def _read_executable(asset: _Asset, raw: bytes) -> bytes:
    try:
        if asset.name.endswith(".zip"):
            with ZipFile(BytesIO(raw)) as archive:
                member = _only_executable(
                    [
                        entry
                        for entry in archive.infolist()
                        if entry.filename == asset.member
                    ]
                )
                if stat.S_IFMT(member.external_attr >> 16) not in {0, stat.S_IFREG}:
                    raise ReleaseError(
                        "GitHub CLI archive must contain a regular executable"
                    )
                with archive.open(member) as stream:
                    executable = stream.read(_MAX_EXECUTABLE + 1)
                size = member.file_size
        else:
            with gzip.GzipFile(fileobj=BytesIO(raw)) as gzip_stream:
                decoded = gzip_stream.read(_MAX_TAR + 1)
            if len(decoded) > _MAX_TAR:
                raise ReleaseError("GitHub CLI archive exceeds the unpacked byte limit")
            with tarfile.open(fileobj=BytesIO(decoded), mode="r:") as archive:
                member = _only_executable(
                    [entry for entry in archive if entry.name == asset.member]
                )
                if member.type not in {tarfile.REGTYPE, tarfile.AREGTYPE}:
                    raise ReleaseError(
                        "GitHub CLI archive must contain a regular executable"
                    )
                with archive.extractfile(member) as stream:
                    executable = stream.read(_MAX_EXECUTABLE + 1)
                size = member.size
    except (BadZipFile, EOFError, OSError, RuntimeError, tarfile.TarError, zlib.error):
        raise ReleaseError("GitHub CLI archive is truncated or unreadable") from None
    if not 0 < len(executable) == size <= _MAX_EXECUTABLE:
        raise ReleaseError("GitHub CLI archive executable size disagrees")
    return executable


class GhReleaseBootstrap:
    """Download and install the one reviewed release for the current runner."""

    def __init__(self, *, runner: Runner = run_bounded):
        self._runner = runner

    def _call(
        self,
        argv: tuple[str, ...],
        operation: str,
        limit: int,
        *,
        private_home: Path | None = None,
    ) -> bytes:
        environment = {"PATH": os.defpath}
        if private_home is not None:
            environment.update(
                HOME=str(private_home),
                XDG_STATE_HOME=str(private_home / "state"),
                XDG_CACHE_HOME=str(private_home / "cache"),
                XDG_CONFIG_HOME=str(private_home / "config"),
            )
        try:
            result = self._runner(
                argv,
                body=None,
                credentials=environment,
                timeout=90,
                limit=limit,
            )
        except GitHubTransportError as exc:
            raise ReleaseError(f"GitHub CLI {operation} failed: {exc}") from None
        if result.returncode:
            raise ReleaseError(f"GitHub CLI {operation} failed")
        return result.stdout

    def _download(self, asset: _Asset) -> bytes:
        url = f"https://github.com/cli/cli/releases/download/v{_VERSION}/{asset.name}"
        raw = self._call(
            (
                "/usr/bin/curl",
                "--disable",
                "--fail",
                "--silent",
                "--location",
                "--retry",
                "3",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "--max-filesize",
                str(_MAX_DOWNLOAD),
                url,
            ),
            "release download",
            _MAX_DOWNLOAD,
        )
        if len(raw) > _MAX_DOWNLOAD or sha256(raw).hexdigest() != asset.sha256:
            raise ReleaseError("GitHub CLI release checksum or size disagrees")
        return raw

    def install(self, scratch: Path) -> Path:
        asset = _ASSETS.get((platform.system(), platform.machine()))
        if asset is None:
            raise ReleaseError("unsupported GitHub CLI release host")
        scratch = scratch.resolve(strict=True)
        payload = _read_executable(asset, self._download(asset))
        directory = Path(mkdtemp(dir=scratch, prefix="gh-release."))
        executable = directory / "gh"
        try:
            with executable.open("xb") as stream:
                stream.write(payload)
            executable.chmod(0o700)
            version = self._call(
                (str(executable), "--version"),
                "version probe",
                4096,
                private_home=directory,
            )
            if version.split(None, 3)[:3] != [b"gh", b"version", _VERSION.encode()]:
                raise ReleaseError("GitHub CLI version does not match the reviewed pin")
        except BaseException:
            shutil.rmtree(directory)
            raise
        return executable


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(GhReleaseBootstrap().install(args.scratch))
    except (ReleaseError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
