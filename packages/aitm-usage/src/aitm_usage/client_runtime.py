"""Native process and input boundaries for explicitly selected client callbacks."""

import os
import subprocess
from collections.abc import Iterator, Mapping
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO, Protocol

OWNER_NAMESPACE = "aitm-isolated-owner-proposal-v1"
OWNER_PRINCIPAL = "aitm-qualification-owner"
_SSH_KEYGEN = "/usr/bin/ssh-keygen"


@dataclass(frozen=True, slots=True)
class ClientCommand:
    executable: Path
    arguments: tuple[str, ...]
    directory: Path
    environment: Mapping[str, str]


class ClientChild(Protocol):
    @property
    def pid(self) -> int: ...

    def poll(self) -> int | None: ...

    def wait(self, *, timeout: float) -> int: ...


class ClientLauncher(Protocol):
    def start(
        self, command: ClientCommand, stdout: BinaryIO, stderr: BinaryIO
    ) -> AbstractContextManager[ClientChild]: ...


class NativeClientLauncher:
    @contextmanager
    def start(
        self, command: ClientCommand, stdout: BinaryIO, stderr: BinaryIO
    ) -> Iterator[ClientChild]:
        if not command.executable.is_absolute() or not command.directory.is_absolute():
            raise ValueError(
                "Client process requires explicitly selected absolute paths"
            )
        with subprocess.Popen(
            (str(command.executable), *command.arguments),
            env=command.environment,
            cwd=command.directory,
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=stderr,
            umask=0o077,
        ) as child:
            try:
                yield child
            finally:
                # Popen owns and reaps the exact child. No PID lookup or signal
                # is used after its handle reports exit.
                if child.poll() is None:
                    child.kill()
                    child.wait()


class CallbackInput(Protocol):
    def read(self, stream: BinaryIO, limit: int) -> bytes: ...


class CallbackTooLarge(ValueError):
    """The selected callback exceeded its protocol's input bound."""


class NativeCallbackInput:
    def read(self, stream: BinaryIO, limit: int) -> bytes:
        if limit < 0:
            raise ValueError("Invalid client callback input limit")
        raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise CallbackTooLarge("Client callback input exceeds its byte limit")
        return raw


class OwnerProof(Protocol):
    def create_key(self, key: Path) -> None: ...

    def sign(self, key: Path, payload: bytes) -> bytes: ...

    def verify(
        self, control: Path, owner: bytes, payload: bytes, signature: bytes
    ) -> bool: ...


class SshOwnerProof:
    """Sign and verify only the isolated qualification owner namespace."""

    @staticmethod
    def create_key(key: Path) -> None:
        subprocess.run(
            [_SSH_KEYGEN, "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
            check=True,
            timeout=10,
            capture_output=True,
        )

    @staticmethod
    def sign(key: Path, payload: bytes) -> bytes:
        return subprocess.run(
            [_SSH_KEYGEN, "-Y", "sign", "-n", OWNER_NAMESPACE, "-f", str(key)],
            input=payload,
            check=True,
            timeout=10,
            capture_output=True,
        ).stdout

    @staticmethod
    def verify(control: Path, owner: bytes, payload: bytes, signature: bytes) -> bool:
        if len(signature) > 4096:
            return False
        with TemporaryDirectory(dir=control) as path:
            signers = Path(path) / "allowed"
            detached = Path(path) / "signature"
            for location, content in ((signers, owner), (detached, signature)):
                fd = os.open(
                    location,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600,
                )
                with os.fdopen(fd, "wb") as out:
                    out.write(content)
            result = subprocess.run(
                [
                    _SSH_KEYGEN,
                    "-Y",
                    "verify",
                    "-f",
                    str(signers),
                    "-I",
                    OWNER_PRINCIPAL,
                    "-n",
                    OWNER_NAMESPACE,
                    "-s",
                    str(detached),
                ],
                input=payload,
                capture_output=True,
                timeout=10,
                check=False,
            )
            return (
                result.returncode == 0
                and signers.read_bytes() == owner
                and detached.read_bytes() == signature
            )


CLIENT_LAUNCHER: ClientLauncher = NativeClientLauncher()
CALLBACK_INPUT: CallbackInput = NativeCallbackInput()
OWNER_PROOF: OwnerProof = SshOwnerProof()
