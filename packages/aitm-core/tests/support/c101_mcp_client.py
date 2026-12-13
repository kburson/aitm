"""Drive the disposable MCP fixture over bounded stdio subprocess pipes."""

import json
import os
import select
import subprocess
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryFile
from time import monotonic
from typing import BinaryIO

_SERVER = Path(__file__).with_name("c101_mcp_stdio.py").resolve()


class McpClient:
    def __init__(self, stdin: BinaryIO, stdout: BinaryIO, timeout: float):
        self._stdin = stdin
        self._stdout = stdout
        self._timeout = timeout
        self._last_id = 0
        self._buffer = b""

    def _send(self, message: dict, params: dict | None) -> None:
        if params is not None:
            message["params"] = params
        self._stdin.write(json.dumps(message).encode("utf-8") + b"\n")
        self._stdin.flush()

    def notify(self, method: str, params: dict | None = None) -> None:
        self._send({"jsonrpc": "2.0", "method": method}, params)

    def request(self, method: str, params: dict | None = None) -> dict:
        self._last_id += 1
        self._send({"jsonrpc": "2.0", "id": self._last_id, "method": method}, params)
        deadline = monotonic() + self._timeout
        while b"\n" not in self._buffer:
            remaining = deadline - monotonic()
            if (
                remaining <= 0
                or not select.select([self._stdout], [], [], remaining)[0]
            ):
                raise TimeoutError(f"MCP fixture did not reply to {method}.")
            chunk = os.read(self._stdout.fileno(), 65536)
            if not chunk:
                raise EOFError(f"MCP fixture exited before replying to {method}.")
            self._buffer += chunk
        frame, self._buffer = self._buffer.split(b"\n", 1)
        response = json.loads(frame.decode("utf-8"))
        if (
            not isinstance(response, dict)
            or response.get("jsonrpc") != "2.0"
            or type(response.get("id")) is not int
            or response["id"] != self._last_id
            or ("result" in response) == ("error" in response)
        ):
            raise ValueError(f"MCP fixture returned an invalid response to {method}.")
        return response

    def _assert_eof(self) -> None:
        if (
            not self._buffer
            and not select.select([self._stdout], [], [], self._timeout)[0]
        ):
            raise TimeoutError("MCP fixture did not close stdout.")
        if self._buffer or os.read(self._stdout.fileno(), 1):
            raise ValueError("MCP fixture wrote an unexpected extra frame.")


@contextmanager
def open_mcp(
    python: Path,
    root: Path,
    env: Mapping[str, str],
    *,
    timeout: float = 60,
) -> Iterator[McpClient]:
    with (
        TemporaryFile() as diagnostics,
        subprocess.Popen(
            [python, "-I", _SERVER],
            cwd=root,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=diagnostics,
        ) as process,
    ):
        assert process.stdin is not None and process.stdout is not None
        client = McpClient(process.stdin, process.stdout, timeout)
        try:
            yield client
            process.stdin.close()
            exit_code = process.wait(timeout=timeout)
            if exit_code:
                diagnostics.seek(0)
                detail = diagnostics.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"MCP fixture exited with {exit_code}: {detail}")
            client._assert_eof()
        except EOFError as error:
            diagnostics.seek(0)
            detail = diagnostics.read().decode("utf-8", errors="replace")
            if detail:
                error.add_note(detail)
            raise
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=timeout)
